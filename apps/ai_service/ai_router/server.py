"""FastAPI Decision Router Service powered by Quyet-1.0-Small.

Runs in an isolated container (transformers >= 5.17) so it never conflicts with
FlagEmbedding's transformers < 4.52 requirement in ai-rag-service, while staying
warm in RAM for ~50-150ms routing decisions.
"""

from __future__ import annotations

import logging
import os
import re
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("ai_router")

MODEL_ID = os.getenv("QUYET_MODEL_ID", "chinhnc/Quyet-1.0-Small")
DEVICE = os.getenv("QUYET_DEVICE", "auto")
CONFIDENCE_THRESHOLD = float(os.getenv("ROUTER_CONFIDENCE_THRESHOLD", "0.70"))
NOUL_THRESHOLD = float(os.getenv("ROUTER_NOUL_THRESHOLD", "0.50"))
_HTML_TAG_RE = re.compile(r"<[^>]+>")


def _resolve_device(raw: str) -> str:
    import torch

    val = str(raw or "auto").strip().lower()
    if val in {"", "auto"}:
        if torch.cuda.is_available():
            return "cuda"
        if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            return "mps"
        return "cpu"
    if val.startswith("cuda") and not torch.cuda.is_available():
        logger.warning("QUYET_DEVICE=%s requested but CUDA unavailable; falling back to cpu.", val)
        return "cpu"
    if val == "mps" and not (hasattr(torch.backends, "mps") and torch.backends.mps.is_available()):
        logger.warning("QUYET_DEVICE=mps requested but MPS unavailable; falling back to cpu.")
        return "cpu"
    return val


def _resolve_threads() -> int:
    cpu_count = max(1, os.cpu_count() or 4)
    raw = str(os.getenv("TORCH_NUM_THREADS", "auto")).strip().lower()
    if raw in {"", "auto", "0"}:
        return cpu_count
    try:
        v = int(raw)
        if v > 0:
            return min(v, cpu_count)
    except ValueError:
        pass
    return cpu_count

NEW_PREFIX = re.compile(r"^(?:câu hỏi mới|new question|/new)\s*:?\s*", re.IGNORECASE)
FOLLOW_UP_PREFIX = re.compile(
    r"^(?:bổ sung(?: thông tin)?|đính chính|additional information|correction|/add)\s*:?\s*",
    re.IGNORECASE,
)

ROUTE_CRITERIA: Dict[str, str] = {
    "DIRECT_CHAT": "Greeting, thanks, or general chat that does not need ERP database or customs law lookup.",
    "ERP_DATA": "Query internal ERPNext trade case data: landed cost, LCV, vessel, ETA, port, documents, or exceptions.",
    "DEEP_RAG": "Classify product HS code (4-8 digits) or query Vietnam customs law, tariff schedule, circulars (TT31, TT85, ND26, TT02, VBHN05), or GIR rules.",
    "HYBRID_ERP_RAG": "Needs both internal ERPNext trade case details/items AND HS code classification or customs law analysis.",
}

TURN_CRITERIA: Dict[str, str] = {
    "FOLLOW_UP": "Directly answers pending_questions or adds product/case details for active_question.",
    "NEW_QUESTION": "Starts a new independent question or switches to a different topic.",
}

_state: Dict[str, Any] = {
    "model": None,
    "loaded": False,
    "started_at": time.time(),
    "load_seconds": None,
    "load_error": None,
}


class RouteRequest(BaseModel):
    message: str = Field(..., min_length=1)
    case_id: Optional[str] = None
    active_question: str = ""
    supplements: List[str] = Field(default_factory=list)
    pending_questions: List[str] = Field(default_factory=list)
    recent_turns: List[Dict[str, str]] = Field(default_factory=list)
    forced_action: Optional[str] = None


def _extract_choice(entry: Any, fallback_key: str) -> tuple[str, float, Dict[str, float]]:
    """Parse Quyet choice output robustly across package minor versions."""
    if isinstance(entry, dict):
        # Look for probability mapping under common keys
        probs_raw = (
            entry.get("probabilities")
            or entry.get("probs")
            or entry.get("scores")
            or entry.get("distribution")
        )
        probs: Dict[str, float] = {}
        if isinstance(probs_raw, dict):
            probs = {str(k): float(v) for k, v in probs_raw.items() if isinstance(v, (int, float))}

        label = (
            entry.get("answer")
            or entry.get("choice")
            or entry.get("label")
            or entry.get("value")
        )
        prob = entry.get("probability") or entry.get("confidence") or entry.get("prob")

        if not probs and all(isinstance(v, (int, float)) for v in entry.values()) and entry:
            probs = {str(k): float(v) for k, v in entry.items()}

        if (label is None or str(label) not in probs) and probs:
            best_k, best_v = max(probs.items(), key=lambda kv: kv[1])
            label = label or best_k
            if prob is None:
                prob = best_v

        if label is None:
            label = fallback_key
        if prob is None:
            prob = float(probs.get(str(label), 0.5))
        return str(label), round(float(prob), 4), {k: round(v, 4) for k, v in probs.items()}

    if isinstance(entry, str):
        return entry, 1.0, {entry: 1.0}
    return fallback_key, 0.0, {}


def _extract_noul(entry: Any) -> tuple[bool, float]:
    """Parse Quyet boolean (`noul`) output: `noul` holds P(True), while `confidence` holds max(p, 1-p)."""
    if isinstance(entry, bool):
        return entry, 1.0 if entry else 0.0
    if isinstance(entry, (int, float)):
        p = float(entry)
        return p >= NOUL_THRESHOLD, round(p, 4)
    if isinstance(entry, dict):
        if isinstance(entry.get("noul"), (int, float)):
            p_true = float(entry["noul"])
            return p_true >= NOUL_THRESHOLD, round(p_true, 4)
        probs = entry.get("probabilities") or entry.get("probs") or {}
        if isinstance(probs, dict):
            for true_key in (True, "true", "True", "yes", "1"):
                if true_key in probs and isinstance(probs[true_key], (int, float)):
                    p = float(probs[true_key])
                    return p >= NOUL_THRESHOLD, round(p, 4)
    return False, 0.0


def _resolve_model_source(model_id: str) -> str:
    """Resolve Quyet model from local HuggingFace cache first to avoid startup network timeouts."""
    local_dir = Path(str(model_id)).expanduser()
    if local_dir.is_dir():
        return str(local_dir)

    try:
        from huggingface_hub import snapshot_download

        local_path = snapshot_download(model_id, local_files_only=True)
        snap = Path(local_path)
        has_config = (snap / "quyet_config.json").is_file()
        has_weights = any(
            candidate.is_file()
            for pattern in ("*.safetensors", "*.bin")
            for candidate in snap.glob(pattern)
        )
        if has_config and has_weights:
            logger.info("Resolved Quyet model '%s' from local cache: %s", model_id, local_path)
            return local_path
        logger.warning(
            "Local cache for Quyet model '%s' at %s is incomplete; falling back to Hub resolution.",
            model_id,
            local_path,
        )
    except Exception as exc:
        logger.info("Local cache miss for Quyet model '%s' (%s); falling back to Hub.", model_id, exc)

    return model_id


@asynccontextmanager
async def lifespan(_app: FastAPI):
    t0 = time.perf_counter()
    try:
        import torch
        import quyet

        threads = _resolve_threads()
        torch.set_num_threads(threads)
        active_device = _resolve_device(DEVICE)
        logger.info(
            "Loading Quyet decision model '%s' on device='%s' (cpu_count=%s, torch_threads=%d)...",
            MODEL_ID,
            active_device,
            os.cpu_count(),
            torch.get_num_threads(),
        )
        model_source = _resolve_model_source(MODEL_ID)
        try:
            model = quyet.load(model_source, device=active_device)
        except Exception as dev_exc:
            if active_device != "cpu":
                logger.warning("Failed to load Quyet on '%s' (%s); retrying on cpu.", active_device, dev_exc)
                active_device = "cpu"
                model = quyet.load(model_source, device="cpu")
            else:
                raise
        # Warm up forward pass once so first user request has zero cold-start overhead
        _ = model.predict(
            {"message": "Xin chào"},
            {
                "route": {
                    "type": "choice",
                    "instructions": "Chọn nhánh xử lý phù hợp.",
                    "criteria": ROUTE_CRITERIA,
                }
            },
        )
        _state["model"] = model
        _state["loaded"] = True
        _state["active_device"] = active_device
        _state["cpu_count"] = max(1, os.cpu_count() or 4)
        _state["torch_threads"] = int(torch.get_num_threads())
        _state["load_seconds"] = round(time.perf_counter() - t0, 2)
        logger.info("Quyet model '%s' ready on '%s' in %.2fs.", MODEL_ID, active_device, _state["load_seconds"])
    except Exception as exc:
        _state["load_error"] = str(exc)
        logger.exception("Failed to load Quyet model '%s': %s", MODEL_ID, exc)
    yield
    _state["model"] = None
    _state["loaded"] = False


app = FastAPI(title="AI Decision Router Service (Quyet-1.0-Small)", lifespan=lifespan)


@app.get("/health")
def health() -> Dict[str, Any]:
    return {
        "status": "ok" if _state["loaded"] else "degraded",
        "model_id": MODEL_ID,
        "device": _state.get("active_device") or DEVICE,
        "cpu_count": _state.get("cpu_count"),
        "torch_threads": _state.get("torch_threads"),
        "model_loaded": _state["loaded"],
        "load_seconds": _state["load_seconds"],
        "load_error": _state["load_error"],
        "uptime_seconds": round(time.time() - _state["started_at"], 1),
    }


@app.post("/route")
def route_message(req: RouteRequest) -> Dict[str, Any]:
    if not _state["loaded"] or _state["model"] is None:
        raise HTTPException(status_code=503, detail=f"Quyet model not loaded: {_state['load_error']}")

    t0 = time.perf_counter()
    msg = req.message.strip()

    # 1. Decide turn_action first (deterministic 0ms pre-filter or focused Quyet call)
    explicit_turn_action: Optional[str] = None
    turn_method = "QUYET"
    if req.forced_action in {"FOLLOW_UP", "NEW_QUESTION"}:
        explicit_turn_action = req.forced_action
        turn_method = "FORCED"
    elif not req.active_question.strip():
        explicit_turn_action = "NEW_QUESTION"
        turn_method = "FIRST_TURN"
    elif NEW_PREFIX.match(msg):
        explicit_turn_action = "NEW_QUESTION"
        turn_method = "PREFIX"
    elif FOLLOW_UP_PREFIX.match(msg):
        explicit_turn_action = "FOLLOW_UP"
        turn_method = "PREFIX"

    if explicit_turn_action is not None:
        turn_action = explicit_turn_action
        turn_conf = 1.0
        turn_probs = {explicit_turn_action: 1.0}
    else:
        turn_state: Dict[str, Any] = {
            "user_message": msg,
            "active_question": _HTML_TAG_RE.sub(" ", req.active_question).strip()[:280],
        }
        if req.pending_questions:
            turn_state["pending_questions"] = [
                _HTML_TAG_RE.sub(" ", p).strip()[:180] for p in req.pending_questions[:3]
            ]
        turn_raw = _state["model"].predict(
            turn_state,
            {
                "turn_action": {
                    "type": "choice",
                    "instructions": "Is user_message directly answering pending_questions or adding details to active_question, or is it a brand new question?",
                    "criteria": TURN_CRITERIA,
                }
            },
        )
        turn_ans = turn_raw.get("answers", turn_raw) if isinstance(turn_raw, dict) else {}
        turn_action, turn_conf, turn_probs = _extract_choice(turn_ans.get("turn_action"), "NEW_QUESTION")

    # 2. Build clean route_state:
    #    - For NEW_QUESTION, isolate user_message strictly so previous ERP/HTML turns never bias routing.
    #    - For FOLLOW_UP, include active_question + pending_questions (plain text) for context continuity.
    route_state: Dict[str, Any] = {"user_message": msg}
    if turn_action == "FOLLOW_UP" and req.active_question.strip():
        route_state["active_question"] = _HTML_TAG_RE.sub(" ", req.active_question).strip()[:280]
        if req.pending_questions:
            route_state["pending_questions"] = [
                _HTML_TAG_RE.sub(" ", p).strip()[:160] for p in req.pending_questions[:2]
            ]

    route_questions: Dict[str, Any] = {
        "route": {
            "type": "choice",
            "instructions": "Select the single best handling route for user_message.",
            "criteria": ROUTE_CRITERIA,
        },
        "need_costing": {
            "type": "noul",
            "instructions": "The user asks about ERP costs, landed cost variance, budget, or LCV.",
        },
        "need_tracking": {
            "type": "noul",
            "instructions": "The user asks about shipment tracking, vessel, carrier, port, ETA, or delay.",
        },
        "need_docs_customs": {
            "type": "noul",
            "instructions": "The user asks about trade documents, customs declarations, case line items, or exceptions.",
        },
    }

    raw_output = _state["model"].predict(route_state, route_questions)
    answers = raw_output.get("answers", raw_output) if isinstance(raw_output, dict) else {}

    route_label, route_conf, route_probs = _extract_choice(answers.get("route"), "ERP_DATA")

    need_costing, p_costing = _extract_noul(answers.get("need_costing"))
    need_tracking, p_tracking = _extract_noul(answers.get("need_tracking"))
    need_docs_customs, p_docs = _extract_noul(answers.get("need_docs_customs"))

    # If user is answering a pending DeepRAG clarification question (FOLLOW_UP), keep route in RAG family
    if turn_action == "FOLLOW_UP" and req.pending_questions and route_label == "DIRECT_CHAT":
        route_label = "DEEP_RAG"

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
    needs_llm_fallback = route_conf < CONFIDENCE_THRESHOLD

    return {
        "success": True,
        "model_id": MODEL_ID,
        "elapsed_ms": elapsed_ms,
        "turn_action": turn_action,
        "turn_method": turn_method,
        "turn_confidence": turn_conf,
        "turn_probs": turn_probs,
        "route": route_label,
        "route_confidence": route_conf,
        "route_probs": route_probs,
        "confidence_threshold": CONFIDENCE_THRESHOLD,
        "needs_llm_fallback": needs_llm_fallback,
        "sub_tools": {
            "need_costing": need_costing,
            "need_tracking": need_tracking,
            "need_docs_customs": need_docs_customs,
        },
        "sub_tool_probs": {
            "need_costing": p_costing,
            "need_tracking": p_tracking,
            "need_docs_customs": p_docs,
        },
    }
