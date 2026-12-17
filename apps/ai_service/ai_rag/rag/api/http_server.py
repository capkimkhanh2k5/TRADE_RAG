"""Persistent FastAPI sidecar keeping DeepRAG (BGE-M3 + m3/Qwen3 Cascade + Graph) warm in RAM."""

from __future__ import annotations

import hashlib
import json
import logging
import os
import threading
import time
from contextlib import asynccontextmanager
from typing import Any, Callable, Dict, Generator, List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field

from config.settings import DEFAULT_MODEL_PRESET
from rag.api.cli import _diagnostics, _source_location, _visible_sources
from rag.embedding.bge_m3 import Embedder
from rag.llm.context.builder import compose_query, load_generation_graph, prepare_context
from rag.llm.contracts.errors import LLMError, RequestPlanError
from rag.llm.generation.answering import generate_answer
from rag.llm.generation.recovery import recover_answer
from rag.llm.providers.budget import ContextBudgetError
from rag.llm.providers.client import RAGClient
from rag.retrieval.query_planning import QueryPlanner
from rag.retrieval.retriever import Retriever
from rag.vectordb.postgres import connect

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("ai_rag_service")

REDIS_CACHE_URL = os.getenv("RAG_REDIS_CACHE_URL", "redis://redis-cache:6379/1")
CACHE_TTL_SECONDS = int(os.getenv("RAG_CACHE_TTL_SECONDS", "21600"))
PREWARM_CASCADE = os.getenv("RAG_PREWARM_CASCADE", "true").lower() in {"1", "true", "yes"}
RAG_MODEL_PRESET = os.getenv("RAG_MODEL_PRESET", "").strip() or None

_rag_lock = threading.Lock()
_runtime: Dict[str, Any] = {
    "ready": False,
    "conn": None,
    "embedder": None,
    "retriever": None,
    "graph": None,
    "client": None,
    "planner": None,
    "redis": None,
    "snapshot": None,
    "profile": None,
    "started_at": time.time(),
    "load_seconds": None,
    "load_error": None,
    "warm_models": [],
}


class DeepRagRequest(BaseModel):
    query: str = Field(..., min_length=1)
    supplements: List[str] = Field(default_factory=list)
    erp_context: Optional[str] = None
    use_cache: bool = True
    legal_only: bool = False
    model_preset: Optional[str] = None


def _init_redis():
    try:
        import redis

        r = redis.from_url(REDIS_CACHE_URL, decode_responses=True, socket_connect_timeout=2, socket_timeout=2)
        r.ping()
        logger.info("Connected Redis Query Cache at %s", REDIS_CACHE_URL)
        return r
    except Exception as exc:
        logger.warning("Redis Query Cache unavailable (%s) — continuing without cache.", exc)
        return None


def _ensure_pg_connection() -> None:
    """Reconnect PostgreSQL transparently if connection dropped."""
    conn = _runtime.get("conn")
    needs_reconnect = conn is None or getattr(conn, "closed", False)
    if not needs_reconnect:
        try:
            conn.execute("SELECT 1")
        except Exception:
            needs_reconnect = True

    if needs_reconnect:
        logger.info("Reconnecting PostgreSQL for DeepRAG service...")
        try:
            if conn is not None:
                conn.close()
        except Exception:
            pass
        new_conn = connect()
        new_conn.execute("SET default_transaction_read_only = on")
        _runtime["conn"] = new_conn
        if _runtime.get("retriever") is not None:
            _runtime["retriever"].conn = new_conn


def _cache_key(full_query: str, model_preset: str) -> str:
    norm = " ".join(full_query.strip().lower().split())
    digest = hashlib.sha256(f"{norm}|{model_preset}".encode("utf-8")).hexdigest()[:32]
    snap = _runtime.get("snapshot") or "unknown"
    return f"deeprag:v10:{snap}:{digest}"


def _cache_get(key: str) -> Optional[Dict[str, Any]]:
    r = _runtime.get("redis")
    if r is None:
        return None
    try:
        raw = r.get(key)
        if raw:
            return json.loads(raw)
    except Exception as exc:
        logger.debug("Redis get skipped: %s", exc)
    return None


def _cache_set(key: str, payload: Dict[str, Any]) -> None:
    r = _runtime.get("redis")
    if r is None:
        return
    try:
        r.setex(key, CACHE_TTL_SECONDS, json.dumps(payload, ensure_ascii=False, default=str))
    except Exception as exc:
        logger.debug("Redis set skipped: %s", exc)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    t0 = time.perf_counter()
    try:
        from rag.utils.hardware import configure_torch_runtime

        hw = configure_torch_runtime()
        _runtime["hardware"] = hw
        logger.info(
            "Warming up DeepRAG service (device=%s, cpu_count=%s, torch_threads=%s, cuda=%s, mps=%s)...",
            hw["device"],
            hw["cpu_count"],
            hw["torch_threads"],
            hw["cuda_available"],
            hw["mps_available"],
        )
        client = RAGClient(model_preset=RAG_MODEL_PRESET, allow_fallback=True)
        conn = connect()
        conn.execute("SET default_transaction_read_only = on")

        embedder = Embedder()
        planner = QueryPlanner(client)
        retriever = Retriever(conn, embedder, query_planner=planner)
        if not getattr(retriever, "unified_policy", None):
            raise RuntimeError("No active unified retrieval policy loaded.")

        graph = load_generation_graph(retriever)
        warm_models = [embedder.cfg.get("model", "BAAI/bge-m3")]

        if PREWARM_CASCADE and getattr(retriever, "unified_policy", None):
            from rag.retrieval.unified import UnifiedRetrieval

            logger.info("Pre-warming Cascade rerankers: m3 + qwen...")
            if not hasattr(retriever, "_unified_retrieval"):
                retriever._unified_retrieval = UnifiedRetrieval(retriever, retriever.unified_policy)
            retriever._unified_retrieval.encoder("m3")
            warm_models.append("BAAI/bge-reranker-v2-m3")
            if retriever.unified_policy.get("model") == "cascade":
                retriever._unified_retrieval.encoder("qwen")
                warm_models.append("Qwen/Qwen3-Reranker-0.6B")

        _runtime.update(
            {
                "ready": True,
                "conn": conn,
                "embedder": embedder,
                "retriever": retriever,
                "graph": graph,
                "client": client,
                "planner": planner,
                "redis": _init_redis(),
                "snapshot": retriever.snapshot,
                "profile": retriever.profile,
                "load_seconds": round(time.perf_counter() - t0, 2),
                "warm_models": warm_models,
            }
        )
        logger.info(
            "DeepRAG service READY in %.2fs | snapshot=%s | models=%s",
            _runtime["load_seconds"],
            retriever.snapshot,
            warm_models,
        )
    except Exception as exc:
        _runtime["load_error"] = str(exc)
        logger.exception("Failed to initialize DeepRAG service: %s", exc)
    yield
    conn = _runtime.get("conn")
    if conn is not None:
        try:
            conn.close()
        except Exception:
            pass
    _runtime["ready"] = False


app = FastAPI(title="AI DeepRAG Sidecar Service", lifespan=lifespan)


@app.get("/health")
def health() -> Dict[str, Any]:
    return {
        "status": "ok" if _runtime["ready"] else "degraded",
        "ready": _runtime["ready"],
        "snapshot": _runtime["snapshot"],
        "profile": _runtime["profile"],
        "warm_models": _runtime["warm_models"],
        "hardware": _runtime.get("hardware"),
        "redis_connected": _runtime["redis"] is not None,
        "load_seconds": _runtime["load_seconds"],
        "load_error": _runtime["load_error"],
        "uptime_seconds": round(time.time() - _runtime["started_at"], 1),
    }


def _hs_digits(code: str) -> str:
    return "".join(ch for ch in str(code or "") if ch.isdigit())


def _format_hs8(digits: str) -> str:
    d = _hs_digits(digits)
    if len(d) == 8:
        return f"{d[:4]}.{d[4:6]}.{d[6:8]}"
    if len(d) == 6:
        return f"{d[:4]}.{d[4:6]}"
    if len(d) == 4:
        return f"{d[:2]}.{d[2:4]}"
    return d


def _clean_tariff_label(text: str) -> str:
    t = " ".join(str(text or "").split()).strip()
    while t and t[0] in "-–—• ":
        t = t[1:].strip()
    return t.rstrip(":").strip()


def _node_branch_context(node_id: str, graph: Any) -> str:
    if graph is None or not node_id:
        return ""
    ctx_nodes = []
    for ctx_id in graph.contexts.get(node_id, set()):
        md = graph.nodes.get(ctx_id) or {}
        depth = int(md.get("depth") or 0)
        lbl = _clean_tariff_label(md.get("source_text") or md.get("raw_pdf_text") or "")
        if lbl:
            ctx_nodes.append((depth, ctx_id, lbl))
    ctx_nodes.sort(key=lambda x: (x[0], x[1]))
    branch_labels: List[str] = []
    for _, _, lbl in ctx_nodes:
        if lbl not in branch_labels:
            branch_labels.append(lbl)
    return " → ".join(branch_labels)


def _is_residual_tariff_entry(branch_context: str, leaf_desc: str) -> bool:
    combined = f"{branch_context} {leaf_desc}".lower()
    return any(tok in combined for tok in ("loại khác", "ô tô khác", "xe khác", "phương tiện khác", "khác (", "other"))


def _semantic_rank_indices(
    query_text: str,
    candidate_texts: List[str],
    embedder: Any = None,
) -> List[int]:
    """Rank candidate indices by BGE-M3 dense cosine similarity to query_text (with fast lexical fallback)."""
    if not candidate_texts:
        return []
    q = (query_text or "").strip()[:800]
    if not q:
        return list(range(len(candidate_texts)))

    if embedder is not None:
        try:
            import numpy as np

            cleaned = [t[:300] if t else " " for t in candidate_texts]
            enc = embedder.encode([q, *cleaned], use_cache=True)
            dense = enc.get("dense") if isinstance(enc, dict) else None
            if dense is not None and len(dense) == len(cleaned) + 1:
                qv = dense[0]
                cvs = dense[1:]
                qn = float(np.linalg.norm(qv)) or 1.0
                cn = np.linalg.norm(cvs, axis=1)
                cn = np.where(cn == 0, 1.0, cn)
                sims = (cvs @ qv) / (cn * qn)
                return sorted(range(len(cleaned)), key=lambda i: float(sims[i]), reverse=True)
        except Exception as exc:
            logger.debug("Semantic sibling/leaf ranking fallback to lexical: %s", exc)

    q_tokens = set(w for w in q.lower().split() if len(w) > 1)
    def _lex_score(idx: int) -> int:
        toks = set(w for w in (candidate_texts[idx] or "").lower().split() if len(w) > 1)
        return len(q_tokens & toks)
    return sorted(range(len(candidate_texts)), key=_lex_score, reverse=True)


def _enrich_hs8_candidate(
    item: Dict[str, Any],
    graph: Any = None,
    *,
    query_text: str = "",
    embedder: Any = None,
) -> Optional[Dict[str, Any]]:
    raw_code = str(item.get("ahtn8") or item.get("code") or "").strip()
    digits = _hs_digits(raw_code)
    if len(digits) != 8:
        return None

    node_id = str(item.get("id") or "").strip()
    rec = (graph.records.get(node_id) if graph is not None and node_id else None) or item
    heading = str(rec.get("heading") or digits[:4]).strip()
    chapter = str(rec.get("chapter") or digits[:2]).strip()
    formatted_code = _format_hs8(digits)
    sub_code = f"{digits[:4]}.{digits[4:6]}"
    head_code = f"{digits[:2]}.{digits[2:4]}"

    heading_text = ""
    subheading_text = ""
    parent_hs6_id = ""
    branch_context = _node_branch_context(node_id, graph)

    if graph is not None and node_id:
        for anc_id in graph.ancestors(node_id):
            anc_rec = graph.records.get(anc_id) or {}
            anc_digits = _hs_digits(anc_rec.get("code") or "")
            anc_txt = _clean_tariff_label(anc_rec.get("source_text") or "")
            if anc_digits == heading and anc_txt and not heading_text:
                heading_text = anc_txt[:220]
            elif anc_digits == digits[:6]:
                if not parent_hs6_id:
                    parent_hs6_id = anc_id
                if anc_txt and not subheading_text:
                    subheading_text = anc_txt[:220]

    leaf_desc = str(rec.get("source_text") or item.get("source_text") or "").strip()
    is_residual = _is_residual_tariff_entry(branch_context, leaf_desc)

    sibling_specific_codes: List[Dict[str, str]] = []
    other_branch_contexts: List[str] = []
    if is_residual and graph is not None and parent_hs6_id:
        for sib_id in sorted(graph.children.get(parent_hs6_id, set())):
            if sib_id == node_id:
                continue
            sib_rec = graph.records.get(sib_id) or {}
            sib_digits = _hs_digits(sib_rec.get("ahtn8") or sib_rec.get("code") or "")
            if len(sib_digits) != 8:
                continue
            sib_branch = _node_branch_context(sib_id, graph)
            sib_desc = _clean_tariff_label(sib_rec.get("source_text") or "")
            if sib_branch and sib_branch != branch_context:
                if sib_branch not in other_branch_contexts:
                    other_branch_contexts.append(sib_branch)
            else:
                if sib_desc:
                    sibling_specific_codes.append(
                        {"hs_code": _format_hs8(sib_digits), "description": sib_desc[:120]}
                    )

    # Top-Down Branch Pruning (Stage 2): when a branch has >5 sibling codes, pick Top 5 semantically closest
    sibling_total_count = len(sibling_specific_codes)
    if sibling_total_count > 5:
        texts = [f"{s['hs_code']} {s['description']}" for s in sibling_specific_codes]
        ranked_idx = _semantic_rank_indices(query_text, texts, embedder)[:5]
        selected_siblings = [sibling_specific_codes[i] for i in ranked_idx]
    else:
        selected_siblings = sibling_specific_codes

    crumb_parts = [f"Chương {chapter}", f"Nhóm {head_code}", f"Phân nhóm {sub_code}"]
    if branch_context:
        crumb_parts.append(f"Nhánh: {branch_context}")
    crumb_parts.append(f"Mã HS {formatted_code}")
    breadcrumb = " → ".join(crumb_parts)

    locator = rec.get("locator") or item.get("locator") or {}
    pages = list(locator.get("physical_pages") or [])
    if not pages and locator.get("physical_page") is not None:
        pages = [locator.get("physical_page")]

    return {
        "id": node_id,
        "hs_code": digits,
        "hs_code_formatted": formatted_code,
        "dataset": str(rec.get("dataset") or item.get("dataset") or "tt31"),
        "chapter": chapter,
        "heading": heading,
        "heading_text": heading_text,
        "subheading_text": subheading_text,
        "branch_context": branch_context,
        "is_residual": is_residual,
        "other_branch_contexts": other_branch_contexts[:5],
        "sibling_total_count": sibling_total_count,
        "sibling_specific_codes": selected_siblings,
        "breadcrumb": breadcrumb[:320],
        "description": leaf_desc[:260],
        "document": str(locator.get("document") or ""),
        "page": pages[0] if pages else None,
        "score": round(float(item.get("score") or item.get("rerank_score") or 0.0), 4),
    }


def _plan_requires_leaf8(plan: Optional[Dict[str, Any]], query_text: str) -> bool:
    """Return False when the request explicitly targets 4/6-digit HS codes or pure QA."""
    if isinstance(plan, dict):
        request = plan.get("request")
        if isinstance(request, dict) and isinstance(request.get("objectives"), list) and request["objectives"]:
            classify_levels = [
                int(obj.get("level") or 0)
                for obj in request["objectives"]
                if isinstance(obj, dict) and obj.get("kind") in {"CLASSIFY", "COMPARE"}
            ]
            if not classify_levels:
                return False
            concrete = [lvl for lvl in classify_levels if lvl > 0]
            if concrete and max(concrete) in {4, 6}:
                return False
            return True

    from rag.retrieval.request_plan import explicit_level

    lvl = explicit_level(query_text or "")
    if lvl in {4, 6}:
        return False
    return True


def _resolve_recommended_hs(status: str, ans_obj: Dict[str, Any]) -> Optional[str]:
    """Extract verified recommended HS code (4, 6, or 8 digits) strictly from Proof Contract output.

    Never coerce a 4/6-digit code to 8 digits and never fall back to hs_candidates[0].
    """
    if str(status or "") != "RECOMMENDATION" or not isinstance(ans_obj, dict):
        return None
    raw_rec_hs = (
        ans_obj.get("suggested_hs_code")
        or ans_obj.get("hs_code")
        or ans_obj.get("recommended_hs_code")
        or ""
    )
    rec_digits = _hs_digits(raw_rec_hs)
    if len(rec_digits) in {4, 6, 8}:
        return rec_digits
    return None


def _parent_hs6_text(node_id: str, digits: str, graph: Any) -> str:
    if graph is None or not node_id or len(digits) != 8:
        return ""
    sub6 = digits[:6]
    ancestors_fn = getattr(graph, "ancestors", None)
    if not callable(ancestors_fn):
        return ""
    for anc_id in ancestors_fn(node_id):
        anc_rec = (graph.records.get(anc_id) if getattr(graph, "records", None) else None) or (
            graph.nodes.get(anc_id) if getattr(graph, "nodes", None) else None
        ) or {}
        if _hs_digits(anc_rec.get("code") or "") == sub6:
            return _clean_tariff_label(anc_rec.get("source_text") or "")[:140]
    return ""


def _ensure_leaf8_candidates_in_result(
    result: Dict[str, Any],
    graph: Any,
    query_text: str,
    embedder: Any = None,
    plan: Optional[Dict[str, Any]] = None,
) -> None:
    """Before prepare_context/generate_answer: if retrieval returned 4/6-digit group nodes with <3 leaf 8-digit HS codes,
    expand their 8-digit leaf descendants using tiered semantic selection (without BFS-40 truncation)
    so the primary LLM sees real 8-digit HS codes across all branches and roots."""
    if graph is None:
        return
    key = "hs_candidates" if isinstance(result.get("hs_candidates"), list) else (
        "candidates" if isinstance(result.get("candidates"), list) else None
    )
    if not key:
        return
    if not _plan_requires_leaf8(plan, query_text):
        logger.info("Leaf-8 expansion skipped because request targets 4/6-digit or QA scope.")
        return

    raw = list(result.get(key) or [])
    leaf_codes: set[str] = set()
    non_leaf_roots: List[tuple[str, float]] = []
    for item in raw:
        digits = _hs_digits(item.get("ahtn8") or item.get("code") or "")
        if len(digits) == 8:
            leaf_codes.add(digits)
        else:
            nid = str(item.get("id") or "").strip()
            if nid:
                non_leaf_roots.append((nid, float(item.get("score") or item.get("rerank_score") or 0.0)))

    if len(leaf_codes) >= 3 or not non_leaf_roots:
        return

    from collections import deque

    def _node_data(nid: str) -> Dict[str, Any]:
        rec = graph.records.get(nid) if getattr(graph, "records", None) else None
        if rec:
            return rec
        return (graph.nodes.get(nid) if getattr(graph, "nodes", None) else None) or {}

    def _collect_leaves_from_seeds(seeds: List[str], root_seen: set[str]) -> List[tuple[Dict[str, Any], str, bool]]:
        collected: List[tuple[Dict[str, Any], str, bool]] = []
        q = deque(seeds)
        visited = set(root_seen) | set(seeds)
        while q:
            cur = q.popleft()
            for child_id in sorted(graph.children.get(cur, set())):
                if child_id in visited:
                    continue
                visited.add(child_id)
                child_rec = graph.records.get(child_id) if getattr(graph, "records", None) else None
                node_meta = child_rec or (graph.nodes.get(child_id) if getattr(graph, "nodes", None) else None) or {}
                d = _hs_digits(node_meta.get("ahtn8") or node_meta.get("code") or "")
                if child_rec and len(d) == 8:
                    if d not in leaf_codes and child_id not in seen_ids:
                        seen_ids.add(child_id)
                        bctx = _node_branch_context(child_id, graph)
                        sub6_txt = _parent_hs6_text(child_id, d, graph)
                        leaf_lbl = _clean_tariff_label(child_rec.get("source_text") or "")
                        txt = " ".join(part for part in (_format_hs8(d), sub6_txt, bctx, leaf_lbl) if part)
                        is_res = _is_residual_tariff_entry(bctx, leaf_lbl)
                        collected.append((child_rec, txt, is_res))
                    continue
                q.append(child_id)
        return collected

    def _collect_root_leaf8(root_id: str) -> List[tuple[Dict[str, Any], str, bool]]:
        root_meta = _node_data(root_id)
        root_digits = _hs_digits(root_meta.get("ahtn8") or root_meta.get("code") or "")
        if len(root_digits) <= 4:
            sub6_nodes: List[tuple[str, str]] = []
            direct_leaf8: List[tuple[Dict[str, Any], str, bool]] = []
            q = deque([root_id])
            visited = {root_id}
            while q:
                cur = q.popleft()
                for child_id in sorted(graph.children.get(cur, set())):
                    if child_id in visited:
                        continue
                    visited.add(child_id)
                    child_rec = graph.records.get(child_id) if getattr(graph, "records", None) else None
                    node_meta = child_rec or (graph.nodes.get(child_id) if getattr(graph, "nodes", None) else None) or {}
                    d = _hs_digits(node_meta.get("ahtn8") or node_meta.get("code") or "")
                    if len(d) == 6:
                        bctx = _node_branch_context(child_id, graph)
                        lbl = _clean_tariff_label(node_meta.get("source_text") or node_meta.get("raw_pdf_text") or "")
                        sub6_nodes.append((child_id, " ".join(p for p in (_format_hs8(d), bctx, lbl) if p)))
                        continue
                    if child_rec and len(d) == 8:
                        if d not in leaf_codes and child_id not in seen_ids:
                            seen_ids.add(child_id)
                            bctx = _node_branch_context(child_id, graph)
                            leaf_lbl = _clean_tariff_label(child_rec.get("source_text") or "")
                            txt = " ".join(p for p in (_format_hs8(d), bctx, leaf_lbl) if p)
                            direct_leaf8.append((child_rec, txt, _is_residual_tariff_entry(bctx, leaf_lbl)))
                        continue
                    q.append(child_id)
            if sub6_nodes:
                ranked_sub6 = _semantic_rank_indices(query_text, [s[1] for s in sub6_nodes], embedder)[:4]
                selected_seeds = [sub6_nodes[i][0] for i in ranked_sub6]
                return [*direct_leaf8, *_collect_leaves_from_seeds(selected_seeds, {root_id})]
            return direct_leaf8
        return _collect_leaves_from_seeds([root_id], {root_id})

    seen_ids: set[str] = {str(it.get("id") or "") for it in raw}
    per_root_picks: List[List[tuple[Dict[str, Any], float, str, int]]] = []
    per_root_cap = 4

    for root_id, parent_score in non_leaf_roots[:3]:
        root_leaves = _collect_root_leaf8(root_id)
        if not root_leaves:
            continue
        ranked_idx = _semantic_rank_indices(query_text, [x[1] for x in root_leaves], embedder)
        picked_idx = list(ranked_idx[:per_root_cap])
        # Keep up to 1 top residual leaf ("Loại khác" / CBU) from top-12 if cosine favoured longer descriptive siblings
        if not any(root_leaves[i][2] for i in picked_idx):
            for idx in ranked_idx[per_root_cap:12]:
                if root_leaves[idx][2]:
                    picked_idx = [*picked_idx[: per_root_cap - 1], idx]
                    break
        root_entries: List[tuple[Dict[str, Any], float, str, int]] = []
        for rank_pos, idx in enumerate(picked_idx):
            rec, txt, _ = root_leaves[idx]
            root_entries.append((rec, parent_score, txt, rank_pos))
        per_root_picks.append(root_entries)

    if not per_root_picks:
        return

    # Reserve at least 1 representative per root, then fill up to max_inject=8 by rank_pos + global semantic order
    max_inject = 8
    selected: List[tuple[Dict[str, Any], float, str]] = []
    overflow: List[tuple[Dict[str, Any], float, str]] = []
    for root_entries in per_root_picks:
        selected.append((root_entries[0][0], root_entries[0][1], root_entries[0][2]))
        for rec, pscore, txt, _ in root_entries[1:]:
            overflow.append((rec, pscore, txt))

    if len(selected) < max_inject and overflow:
        overflow_ranked = _semantic_rank_indices(query_text, [x[2] for x in overflow], embedder)
        for i in overflow_ranked[: max_inject - len(selected)]:
            selected.append(overflow[i])

    if len(selected) > 1:
        final_order = _semantic_rank_indices(query_text, [x[2] for x in selected], embedder)
        selected = [selected[i] for i in final_order[:max_inject]]

    injected = [
        {**rec, "score": round(parent_score * 0.98, 4), "expanded_from_group": True}
        for rec, parent_score, _ in selected
    ]
    result[key] = [*raw, *injected]
    logger.info("Leaf-8 expansion injected %d semantically ranked 8-digit HS candidates before context packing.", len(injected))


def _extract_hs_candidates(
    result: Dict[str, Any],
    graph: Any = None,
    *,
    query_text: str = "",
    embedder: Any = None,
) -> List[Dict[str, Any]]:
    """Extract strictly 8-digit final HS leaf candidates enriched with full hierarchy, BranchContext, and Top-Down sibling pruning."""
    raw = list(result.get("hs_candidates") or result.get("candidates") or [])
    out: List[Dict[str, Any]] = []
    seen: set[str] = set()
    for item in raw:
        enriched = _enrich_hs8_candidate(item, graph, query_text=query_text, embedder=embedder)
        if enriched is not None:
            code = enriched["hs_code"]
            if code not in seen:
                seen.add(code)
                out.append(enriched)
            if len(out) >= 6:
                break
    return out


def _group_formatted_sources(
    raw_sources: List[Dict[str, Any]],
    citations_map: Dict[str, str],
) -> List[Dict[str, Any]]:
    """Deduplicate & group citations sharing the same (document, page) while preserving all labels/quotes."""
    grouped: Dict[str, Dict[str, Any]] = {}
    order: List[str] = []
    for s in raw_sources:
        label = str(s.get("label") or "").strip()
        locator = s.get("locator") or {}
        doc_name = str(locator.get("document") or "").strip()
        pages = [int(p) for p in (locator.get("physical_pages") or []) if str(p).isdigit()]
        if not pages and locator.get("physical_page") is not None and str(locator.get("physical_page")).isdigit():
            pages = [int(locator["physical_page"])]
        first_page = pages[0] if pages else None
        printed_page = locator.get("printed_page")
        title = _source_location(s)
        snippet = str(citations_map.get(label) or s.get("text") or "").strip()[:320]
        code = str(s.get("code") or "").strip()
        group_key = f"{doc_name}::p{first_page}" if doc_name else title

        excerpt_item = {
            "id": str(s.get("id") or ""),
            "label": label,
            "code": code,
            "snippet": snippet,
            "pages": pages,
        }
        if group_key not in grouped:
            order.append(group_key)
            grouped[group_key] = {
                "id": str(s.get("id") or ""),
                "label": label,
                "labels": [label] if label else [],
                "document": doc_name,
                "page": first_page,
                "pages": pages,
                "printed_page": printed_page,
                "code": code,
                "title": title,
                "snippet": snippet,
                "excerpts": [excerpt_item],
                "chunk_count": 1,
            }
        else:
            entry = grouped[group_key]
            if label and label not in entry["labels"]:
                entry["labels"].append(label)
            for p in pages:
                if p not in entry["pages"]:
                    entry["pages"].append(p)
            entry["excerpts"].append(excerpt_item)
            entry["chunk_count"] = len(entry["excerpts"])
            if not entry["snippet"] and snippet:
                entry["snippet"] = snippet

    return [grouped[k] for k in order]


def _execute_deep_rag(
    req: DeepRagRequest,
    emit: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    def _progress(step: str) -> None:
        if emit:
            emit(step)

    if not _runtime["ready"]:
        raise HTTPException(status_code=503, detail=f"DeepRAG not ready: {_runtime['load_error']}")

    started = time.perf_counter()
    client = _runtime["client"]
    max_chars = getattr(client.config, "max_input_chars", None)

    supplements = list(req.supplements or [])
    if req.erp_context and req.erp_context.strip():
        supplements.append(f"Ngữ cảnh hồ sơ ERPNext: {req.erp_context.strip()}")
    full_query = compose_query(req.query.strip(), supplements, max_chars)

    model_preset = req.model_preset or getattr(client.config, "model", None) or DEFAULT_MODEL_PRESET
    ckey = _cache_key(full_query, f"{model_preset}|legal_only={req.legal_only}")

    if req.use_cache:
        _progress("Đang kiểm tra bộ nhớ đệm tri thức (Redis Cache)...")
        cached = _cache_get(ckey)
        if cached:
            cached["cache_hit"] = True
            cached["elapsed_ms"] = round((time.perf_counter() - started) * 1000, 1)
            return cached

    with _rag_lock:
        _ensure_pg_connection()
        retriever = _runtime["retriever"]
        graph = _runtime["graph"]
        planner = _runtime["planner"]

        _progress("Đang lập kế hoạch truy vấn pháp lý & phân tích thuật ngữ hải quan...")
        plan_started = time.perf_counter()
        try:
            plan = planner.plan(full_query, legal_only=True) if req.legal_only else planner.plan(full_query)
        except Exception as plan_exc:
            logger.warning("QueryPlanner warning (falling back to raw query): %s", plan_exc)
            plan = None
        planner_ms = round((time.perf_counter() - plan_started) * 1000, 1)

        _progress(
            "Đang truy xuất Hybrid 5 kênh (BGE-M3 Dense/Sparse + BM25 + FTS + Apache AGE) "
            "và chấm điểm Cascade (m3 -> Qwen3)..."
        )
        result = retriever.routed_search(full_query, intent="auto", query_plan=plan)
        retrieval_timings = dict(result.get("timings") or {})
        retrieval_timings["planner_ms"] = planner_ms
        logger.info("DeepRAG retrieval timings: %s", retrieval_timings)
        embedder = _runtime.get("embedder")
        _ensure_leaf8_candidates_in_result(result, graph, full_query, embedder, plan=plan)
        hs_candidates = _extract_hs_candidates(result, graph, query_text=full_query, embedder=embedder)

        _progress("Đang đóng gói ngữ cảnh đồ thị pháp lý (Chú giải, GIR, phân cấp HS)...")
        packing_started = time.perf_counter()
        context = prepare_context(full_query, result, "auto", client.config, graph)
        context["packing_ms"] = (time.perf_counter() - packing_started) * 1000
        context["retrieval_timings"] = retrieval_timings

        _progress("Đang tổng hợp câu trả lời có căn cứ & kiểm chứng Proof Contract (chống ảo giác)...")
        try:
            generated = generate_answer(context, client)
            context, generated = recover_answer(context, generated, result, client, retriever, graph)
        except (ContextBudgetError, LLMError, RequestPlanError) as llm_exc:
            logger.warning("DeepRAG LLM generation fallback triggered: %s", llm_exc)
            top_sources = [
                {
                    "id": str(s.get("id") or ""),
                    "label": str(s.get("label") or ""),
                    "title": _source_location(s),
                    "snippet": str(s.get("text") or "")[:240],
                }
                for s in (context.get("sources") or [])[:5]
            ]
            return {
                "success": True,
                "degraded_llm": True,
                "error": str(llm_exc),
                "status": "REQUIRES_REVIEW",
                "valid": False,
                "answer_text": (
                    "Hệ thống đã truy xuất được các căn cứ pháp lý liên quan từ DeepRAG, "
                    "tuy nhiên bước tổng hợp ngôn ngữ tự nhiên tạm thời quá tải. "
                    "Vui lòng tham khảo các nguồn trích dẫn và ứng viên mã HS bên dưới hoặc thử lại."
                ),
                "recommended_hs_code": None,
                "hs_candidates": hs_candidates,
                "missing_information": [],
                "missing_legal_evidence": [],
                "sources": top_sources,
                "citations": [],
                "snapshot": _runtime["snapshot"],
                "model": getattr(client.config, "model", None),
                "cache_hit": False,
                "elapsed_ms": round((time.perf_counter() - started) * 1000, 1),
                "timings": {"retrieval": retrieval_timings},
            }

    ans_obj = generated.get("answer") or {}
    validation = generated.get("validation") or {}
    gen_meta = generated.get("generation") or {}
    diagnostics = _diagnostics(context, generated)

    visible_sources = _visible_sources(context, generated)
    citations_map = {c.get("label"): c.get("quote", "") for c in (ans_obj.get("citations") or [])}
    raw_for_format = visible_sources if visible_sources else list((context.get("sources") or [])[:4])
    formatted_sources = _group_formatted_sources(raw_for_format, citations_map)
    raw_sources_count = len(visible_sources) if visible_sources else len(raw_for_format)

    status = str(ans_obj.get("status") or "REQUIRES_REVIEW")
    missing_info = list(ans_obj.get("missing_information") or [])
    missing_legal = list(ans_obj.get("missing_legal_evidence") or [])
    recommended_hs = _resolve_recommended_hs(status, ans_obj)

    # Ensure verified 8-digit recommended_hs is promoted to hs_candidates[0] (and enriched if outside top-6 retrieval)
    if recommended_hs and len(recommended_hs) == 8:
        match_idx = next((idx for idx, c in enumerate(hs_candidates) if c.get("hs_code") == recommended_hs), None)
        if match_idx is not None:
            if match_idx > 0:
                hs_candidates = [hs_candidates[match_idx], *hs_candidates[:match_idx], *hs_candidates[match_idx + 1 :]]
        else:
            for rec in (graph.records.values() if graph is not None else []):
                if _hs_digits(rec.get("ahtn8") or rec.get("code") or "") == recommended_hs:
                    enriched_rec = _enrich_hs8_candidate(
                        rec, graph, query_text=full_query, embedder=_runtime.get("embedder")
                    )
                    if enriched_rec is not None:
                        hs_candidates = [enriched_rec, *hs_candidates[:5]]
                    break

    classification_levels = sorted({
        goal["level"]
        for goal in context.get("request", {}).get("objectives", [])
        if goal["kind"] == "CLASSIFY" and goal["level"] in {4, 6, 8}
    })
    payload: Dict[str, Any] = {
        "success": True,
        "status": status,
        "valid": bool(validation.get("valid")),
        "answer_text": str(ans_obj.get("answer") or ""),
        "recommended_hs_code": recommended_hs,
        "classification_levels": classification_levels,
        "hs_candidates": hs_candidates,
        "missing_information": missing_info,
        "followups": list(ans_obj.get("followups") or []),
        "missing_legal_evidence": missing_legal,
        "diagnostics": diagnostics,
        "sources": formatted_sources,
        "raw_sources_count": raw_sources_count,
        "citations": list(ans_obj.get("citations") or []),
        "snapshot": _runtime["snapshot"],
        "model": gen_meta.get("model") or getattr(client.config, "model", None),
        "provider": gen_meta.get("provider"),
        "fallback_used": bool(gen_meta.get("fallback_used")),
        "cache_hit": False,
        "elapsed_ms": round((time.perf_counter() - started) * 1000, 1),
        "timings": {
            "retrieval": retrieval_timings,
            "generation": generated.get("timings") or {},
        },
    }

    if req.use_cache and payload["valid"] and status in {"ANSWERED", "RECOMMENDATION", "MISSING_PRODUCT_INFO"}:
        _cache_set(ckey, payload)

    return payload


class IngestSnapshotRequest(BaseModel):
    staged_document_id: str = Field(..., min_length=1)
    snapshot_id: str = Field(..., min_length=1)
    activate_snapshot: bool = True


def _reload_runtime_locked() -> Dict[str, Any]:
    """Hot-reload PostgreSQL retriever, Apache AGE graph, and snapshot metadata in RAM."""
    t0 = time.perf_counter()
    old_conn = _runtime.get("conn")
    if old_conn is not None:
        try:
            old_conn.close()
        except Exception:
            pass
    conn = connect()
    conn.execute("SET default_transaction_read_only = on")
    embedder = _runtime.get("embedder") or Embedder()
    client = _runtime.get("client") or RAGClient(model_preset=RAG_MODEL_PRESET, allow_fallback=True)
    planner = _runtime.get("planner") or QueryPlanner(client)
    retriever = Retriever(conn, embedder, query_planner=planner)
    if not getattr(retriever, "unified_policy", None):
        raise RuntimeError("No active unified retrieval policy loaded after reload.")
    graph = load_generation_graph(retriever)

    # Preserve already-warmed cross-encoder instances from previous unified retrieval if present
    old_retriever = _runtime.get("retriever")
    old_unified = getattr(old_retriever, "_unified_retrieval", None) if old_retriever is not None else None
    if PREWARM_CASCADE and getattr(retriever, "unified_policy", None):
        from rag.retrieval.unified import UnifiedRetrieval

        unified = UnifiedRetrieval(retriever, retriever.unified_policy)
        if old_unified is not None and getattr(old_unified, "encoders", None):
            unified.encoders.update(old_unified.encoders)
        else:
            unified.encoder("m3")
            if retriever.unified_policy.get("model") == "cascade":
                unified.encoder("qwen")
        retriever._unified_retrieval = unified

    _runtime.update(
        {
            "ready": True,
            "conn": conn,
            "embedder": embedder,
            "retriever": retriever,
            "graph": graph,
            "client": client,
            "planner": planner,
            "snapshot": getattr(retriever, "snapshot", None),
            "profile": getattr(retriever, "profile", None),
            "load_error": None,
        }
    )

    # Invalidate stale Redis DeepRAG query cache
    r = _runtime.get("redis")
    flushed = 0
    if r is not None:
        try:
            keys = list(r.scan_iter(match="deeprag:*", count=200))
            if keys:
                flushed = int(r.delete(*keys) or 0)
        except Exception as exc:
            logger.debug("Redis cache flush skipped: %s", exc)

    elapsed = round(time.perf_counter() - t0, 2)
    logger.info("Hot-reloaded DeepRAG runtime in %.2fs | snapshot=%s | flushed_cache=%d", elapsed, _runtime["snapshot"], flushed)
    return {
        "success": True,
        "snapshot": _runtime["snapshot"],
        "profile": _runtime["profile"],
        "flushed_cache": flushed,
        "reload_seconds": elapsed,
    }


@app.post("/reload")
def reload_runtime() -> Dict[str, Any]:
    with _rag_lock:
        return _reload_runtime_locked()


@app.post("/ingest-snapshot")
def ingest_snapshot(req: IngestSnapshotRequest) -> Any:
    """Run IngestionOrchestrator with the warm BGE-M3 Embedder and hot-reload the active snapshot."""
    from rag.ingestion.jobs.hs_graph_builder import HierarchyValidationError
    from rag.ingestion.jobs.ingestion_orchestrator import IngestionOrchestrator

    with _rag_lock:
        job_id = IngestionOrchestrator.queue_ingestion_job(
            staged_document_id=req.staged_document_id,
            snapshot_id=req.snapshot_id,
        )
        try:
            result = IngestionOrchestrator.execute_job(
                job_id=job_id,
                activate_snapshot=req.activate_snapshot,
                embedder=_runtime.get("embedder"),
            )
        except HierarchyValidationError as exc:
            report = exc.validation_report or {}
            return JSONResponse(
                status_code=422,
                content={
                    "success": False,
                    "job_id": job_id,
                    "error_code": "HS_HIERARCHY_INVALID",
                    "message": str(exc),
                    "invalid_items": report.get("invalid_items", []),
                    "summary": report,
                },
            )
        reload_info = _reload_runtime_locked() if req.activate_snapshot else None
        return {
            "success": True,
            "job_id": job_id,
            "ingestion": result,
            "reload": reload_info,
        }


@app.post("/deep-rag")
def deep_rag(req: DeepRagRequest) -> Dict[str, Any]:
    return _execute_deep_rag(req)


@app.post("/deep-rag-stream")
def deep_rag_stream(req: DeepRagRequest) -> StreamingResponse:
    """NDJSON stream emitting live progress steps followed by the final DeepRAG result."""

    def _gen() -> Generator[str, None, None]:
        # Yield progress lines synchronously via a queue-free generator bridge
        import queue

        q: queue.Queue[Optional[Dict[str, Any]]] = queue.Queue()

        def _worker() -> None:
            try:
                res = _execute_deep_rag(
                    req,
                    emit=lambda step: q.put({"type": "progress", "step": step}),
                )
                q.put({"type": "result", "data": res})
            except Exception as exc:
                logger.exception("Error in deep_rag_stream worker: %s", exc)
                q.put({"type": "error", "error": str(exc)})
            finally:
                q.put(None)

        t = threading.Thread(target=_worker, daemon=True)
        t.start()

        while True:
            try:
                item = q.get(timeout=5.0)
            except queue.Empty:
                # Keep NDJSON connection alive while CPU Cascade reranking runs
                yield json.dumps({"type": "heartbeat"}) + "\n"
                continue
            if item is None:
                break
            yield json.dumps(item, ensure_ascii=False, default=str) + "\n"

    return StreamingResponse(_gen(), media_type="application/x-ndjson")
