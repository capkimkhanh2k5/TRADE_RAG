<div align="center">

# Logistics Wizard & TradeRAG: Multi-Agent Global Trade Copilot & Hierarchical Hybrid RAG

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://python.org)
[![Frappe](https://img.shields.io/badge/Host%20ERP-Frappe%20%2F%20ERPNext%20v15-0089FF.svg)](https://erpnext.com/)
[![FastAPI](https://img.shields.io/badge/AI%20Agents-FastAPI%20Multi--Agent-009688.svg)](https://fastapi.tiangolo.com/)
[![Router](https://img.shields.io/badge/Router-Quyet--1.0--Small-orange.svg)](#tier-0-intent-routing--session-memory)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17%20%2B%20pgvector%20%2B%20Apache%20AGE-336791.svg)](https://www.postgresql.org/)
[![MariaDB](https://img.shields.io/badge/Database-MariaDB-003545.svg)](https://mariadb.org/)
[![Redis](https://img.shields.io/badge/Cache%20%26%20Queue-Redis-DC382D.svg)](https://redis.io/)
[![Embedding](https://img.shields.io/badge/Embedding-BGE--M3%20(Dense%20%2B%20Sparse)-red.svg)](https://huggingface.co/BAAI/bge-m3)
[![Reranker](https://img.shields.io/badge/Reranker-BGE--v2--M3%20%E2%86%92%20Qwen3--0.6B-purple.svg)](https://huggingface.co/BAAI/bge-reranker-v2-m3)
[![LLM Gateway](https://img.shields.io/badge/LLM%20Gateway-CLIProxyAPI%20%2B%20Groq-4F46E5.svg)](#specialized-agents--model-tiering)
[![Docker](https://img.shields.io/badge/Deploy-Docker%20Compose-2496ED.svg)](https://www.docker.com/)

<p align="center">
  An enterprise-grade <b>Multi-Agent AI Copilot</b> integrated with <b>ERPNext Global Trade Operations</b> and a statutory <b>DeepRAG &amp; Knowledge Graph engine</b> for Vietnamese Customs Law &amp; 8-digit Harmonized System (HS) Classification. It combines Tier-0 edge intent routing, thread-safe parallel multi-agent fan-out, 5-channel hybrid search, Apache AGE hierarchy traversal, two-stage neural cascade reranking, and epistemic verification to eliminate hallucinations across trade compliance and operations.
</p>

</div>

---

## ⚡ The Challenge: Why Standard AI & RAG Fail in Global Trade & Customs

Zero-shot LLMs and flat vector search fail on both operational ERP workflows and statutory customs compliance:

- **Strict Hierarchical Constraints**: HS codes are non-flat taxonomies (`Section ➔ Chapter (2) ➔ Heading (4) ➔ Subheading (6) ➔ Tariff Line (8)`). A valid code requires satisfying every parent level's legal scope.
- **Statutory Exclusion Precedence**: Legal notes (Section/Chapter Notes) enforce strict exclusions (e.g., *"Automobile seats are excluded from Ch.94 and governed by Ch.87"*). Flat cosine similarity misses these governing conditions.
- **Rule Hierarchy (GIR 1–6)**: Classification must legally adhere to 6 General Interpretative Rules (GIR) in strict sequence.
- **Premature Assumptions vs. Abstention**: When technical specifications are missing (e.g., voltage, cylinder capacity, CBU/CKD state), standard LLMs hallucinate digits rather than clarifying.
- **ERP Safety & Multi-Domain Operations**: Trade cases span customs, shipments (DEM/DET), landed cost (LCV), warehouse receiving, and exceptions. Allowing an LLM to touch SQL directly or execute unverified mutations risks data corruption and RBAC bypasses.

---

## 🤖 AI Agent System Architecture

Logistics Wizard isolates all AI reasoning from Frappe/ERPNext business state behind strictly typed HTTP boundaries, coordinating **two activation channels**: direct operational form triggers and the **4-Branch Multi-Agent Copilot** (`DIRECT_CHAT`, `ERP_DATA`, `DEEP_RAG`, `HYBRID_ERP_RAG`).

<p align="center">
  <img src="docs/AI_SYSTEM_ARCHITECTURE/Kien-truc-he-thong-AI.png" alt="AI Agent System Architecture" width="100%" />
</p>

### Decoupled Microservice Topology

| Layer / Service | Port | Responsibility | Security & Data Boundary |
|---|---:|---|---|
| **ERPNext Host Adapter** (`apps/logistics_wizard/`) | `8000` | Copilot orchestrator, Frappe ORM/RBAC, action preparation, deterministic math (`predictive_guardian`, LCV) | Holds zero `SYSTEM_PROMPT`s or LLM keys; enforces user permissions, `scoped_signature`, & Layer-2 HTML sanitization |
| **Intent Router Sidecar** (`ai-router-service`) | `8002` | Ultra-fast Tier-0 intent & turn classification via `Quyet-1.0-Small` | Predicts `route`, `turn_action`, `confidence`, and `sub_tools` hints (~500ms) |
| **Multi-Agent Service** (`ai-agent-service`) | `8003` | Stateless FastAPI service housing **8 specialized AI agents**, context compactor, 3-tier LLM gateway, & safe HTML renderer | Zero `import frappe`; authenticated via `X-AI-Agent-Token`; `<erp_facts>` & `<specialist_reports>` prompt-injection isolation |
| **Customs DeepRAG Sidecar** (`ai-rag-service`) | `8001` | 5-channel hybrid search, Apache AGE legal graph, neural cascade reranker, & proof-contract verifier | Read-only legal corpus; Redis query caching keyed by active snapshot & model; Atomic Snapshot Hot Reload |

### Tier-0 Intent Routing & Session Memory

1. **Isolated Conversation State**: Each Copilot session loads its MariaDB `Working State` (`active_question`, `supplements`, `pending_questions`, `last_facts`) and a **6–8 turn sliding window**.
2. **Router + Confidence Gate**: Every query runs through `Quyet-1.0-Small` (`:8002`). Whenever routing confidence drops below **`0.70`** (or when multi-intent cues require disambiguation), an **LLM Confidence Gate** (`gemini-3.5-flash-lite`) arbitrates `turn_action` (`FOLLOW_UP` vs `NEW_QUESTION`) and the execution branch:
   - `DIRECT_CHAT`: General greetings/capabilities — skips MariaDB & DeepRAG completely.
   - `ERP_DATA`: Dispatches either to **Zero-Trust Multi-Case NLQ Analytics** (`analytics_agent`), a **Single Specialist** (1 matched domain), **Parallel Multi-Agent Fan-out** (2–3 matched domains), or unified ERP synthesis.
   - `DEEP_RAG`: Direct statutory & HS classification queries with multi-turn follow-up preservation.
   - `HYBRID_ERP_RAG`: Combines live case data, parallel ERP specialist analysis (when relevant), and DeepRAG statutory evidence.

### Thread-Safe 3-Phase Multi-Agent Fan-out

Because Frappe's `frappe.db` and `frappe.session` are thread-local, multi-domain requests execute via a strict **3-phase fan-out pattern** across both `ERP_DATA` (up to 3 specialists) and `HYBRID_ERP_RAG` (up to 2 ERP specialists concurrently alongside `_call_deep_rag_stream`):

1. **Phase 1 — Prepare & Authorize (Main Thread)**: `prepare_specialist_jobs()` resolves target records, enforces Frappe RBAC (`has_permission`), reads MariaDB facts/overview, and computes deterministic metrics before spawning threads.
2. **Phase 2 — Parallel Inference (Worker Threads)**: `execute_specialist_jobs_parallel()` runs only pure-HTTP calls to `:8003` concurrently via `ThreadPoolExecutor` (wall-clock latency equals the slowest specialist instead of the sum; partial failure of one specialist never aborts the rest).
3. **Phase 3 — Finalize & Synthesize (Main Thread + `Orchestrator`)**: `finalize_specialist_results()` runs post-checks, caches verified `analysis_id` proposals, deduplicates `suggested_actions` & `sources`, and invokes `Orchestrator` (`/v1/chat/synthesize` in `MULTI_AGENT` or `HYBRID_ERP_RAG` mode) to weave specialist reports into a single cohesive Vietnamese executive response (with deterministic section-by-section HTML fallback on synthesis failure).

### Specialized Agents & Model Tiering

| Agent | Role in Copilot & Business Workflows | Endpoint(s) on `:8003` |
|---|---|---|
| **`orchestrator`** | Synthesizes `DIRECT_CHAT`, `ERP_DATA`, `MULTI_AGENT`, & `HYBRID_ERP_RAG`; runs Router Confidence Gate, HS Rerank/Compare, & VNACCS description drafting | `/v1/chat/synthesize`, `/v1/router/gate`, `/v1/hs/rerank`, `/v1/hs/compare`, `/v1/customs/draft-description` |
| **`case_agent`** | Extracts Trade Case onboarding fields from contracts/POs and generates Executive Case Digest v5 | `/v1/case/onboarding`, `/v1/case/digest` |
| **`document_agent`** | Extracts CI/PL/BL shipping entities (OCR) and advises missing documents per Incoterms 2020 | `/v1/document/ocr`, `/v1/document/checklist-advise` |
| **`tracking_agent`** | Analyzes predictive shipment delay, DEM/DET/Storage free-time risk, & drafts partner extension messages | `/v1/tracking/analyze` |
| **`costing_agent`** | Explains estimated vs. actual variance, recommends Landed Cost allocation rules, & parses freight invoices | `/v1/business/analyze`, `/v1/cost/parse-invoice` |
| **`warehouse_agent`** | Reconciles expected vs. received/damaged/missing stock and drafts discrepancy handling notes | `/v1/business/analyze` |
| **`exception_agent`** | Diagnoses shipment exception root causes, Stage Gate blockers, & prioritizes departmental action items | `/v1/business/analyze` |
| **`analytics_agent`** | Plans strictly whitelisted **Zero-Trust Frappe ORM queries** (zero raw SQL) and summarizes multi-case analytics | `/v1/analytics/plan`, `/v1/analytics/summarize` |

Model profiles in `apps/ai_service/core/settings.py` allocate workloads across three tiers with automatic provider pooling & fallback (`CLIProxyAPI ➔ Groq multi-key`):
- **`fast`** (`gemini-3.5-flash-lite`, 8–20s): `case_digest`, `router_gate`, `chat_direct`, `hs_rerank`, `hs_compare`, `analytics_summarize`.
- **`balanced`** (`gemini-3.8-flash-tiered`, 24–36s): `business_cost`, `business_warehouse`, `business_exception`, `tracking_analyze`, `doc_checklist_advise`, `customs_draft_desc`, `chat_erp`, `chat_multi_agent`, `analytics_plan`.
- **`deep`** (`gemini-4-hydrogen-high`, 35s): `chat_hybrid` cross-domain `HYBRID_ERP_RAG` synthesis.

---

## 🏛️ DeepRAG Architecture: Hierarchical Hybrid RAG & Knowledge Graph

TradeRAG (`ai-rag-service :8001`) combines Redis snapshot caching, single-pass query planning, 5-channel lexical/dense/sparse retrieval, Apache AGE graph traversal, two-stage neural cascade reranking, and strict epistemic verification:

<p align="center">
  <img src="docs/AI_SYSTEM_ARCHITECTURE/Kien-truc-RAG.png" alt="DeepRAG System Architecture" width="100%" />
</p>

---

## 🔬 Core DeepRAG Innovations

### 1. Deterministic Ingestion, Content-Hash Cache & Atomic Hot Reload
- **Canonical ID Schema**: Every segment receives a deterministic legal address (e.g., `tariff:tt31:hs8:85171300`, `legal:tt85_2026:art_3_clause_1`, `legal:gir:rule_3b`).
- **Zero-Waste Re-Ingestion**: Ingestion computes a SHA-256 content hash of the combined source and embedding texts. Re-uploaded or amended legal DOCX files achieve **100% vector reuse** on unchanged sections via `embedding_cache`, eliminating redundant embedding inference and preventing chunk duplication.
- **Atomic Snapshot Swap & `/reload`**: New legal documents enter a human-in-the-loop staging queue, compile into a new immutable snapshot synced to `pgvector` and Apache AGE, and swap the `rag.active` pointer atomically with zero downtime while invalidating stale Redis query cache keys.

### 2. Hierarchical Hybrid Retrieval Pipeline (v5)

- **Multi-Channel Direct Search (5 Channels)**: Weighted Reciprocal Rank Fusion combines **Dense** (`BGE-M3` 1024d, `0.35`), **BM25Okapi** (`0.35`), **Learned Sparse** (`BGE-M3` tokens, `0.15`), **Exact Regex Match** (`0.10`), and **PostgreSQL unaccent FTS** (`0.05`).
- **Context Graph Expansion**: Parallel dense & BM25 context retrieval on ancestor-enriched nodes + Apache AGE Cypher traversal merges with direct hits (`Direct: 0.65`, `BM25 Context: 0.125`, `Dense Context: 0.125`, `Graph: 0.10`) into a deduplicated **Top-160 Candidate Pool**.

### 3. Knowledge Graph Engine (PostgreSQL 17 + Apache AGE)
- **Hierarchy Representation**: Nodes represent Sections, Chapters, Headings, Subheadings, Tariff Lines, and Legal Notes.
- **Relational Edges**: `CONTAINS` (ancestor path), `CONTEXT_FOR` (un-coded classification headers), `APPLIES_TO` / `GOVERNS` (scope of notes), and `CONSTRAINED_BY` (exclusions).
- **Depth-12 Ancestor Traversal**: Dynamically pulls the entire statutory path, mandatory chapter exclusions, and sibling codes (160 peer branches) to ground downstream reranking and LLM review.

### 4. Two-Stage Cascade Reranker
- **Stage 1 (High-Throughput Filter)**: `BGE-reranker-v2-m3` scores the top 100 candidates from the 160-item pool.
- **Stage 2 (Deep Attention Cross-Encoder)**: `Qwen3-Reranker-0.6B` deeply re-scores the top 30–40 candidates (while preserving rank order on remaining items up to a 100-item ranked pool).
- **Rank Combination via RRF**: Avoids uncalibrated cross-model logit distortion by combining rank orders (`0.50 Stage 1 + 0.50 Qwen3`) rather than raw logits.

### 5. Generation, Product Review & Epistemic Abstention

- **Proof Contract & Structural Verification**: Enforces valid ASCII 8-digit codes, graph `CONTAINS` hierarchy integrity, and verbatim source citation matching.
- **Independent Batch Reviewer (Confirmation Bias Defense)**: Evaluates product specifications against verbatim legal conditions and **up to 160 sibling branch codes** without seeing the drafter's proposed code.
- **Bounded Legal Recovery**: Triggers at most **1 additional retrieval cycle** if legal evidence gaps are recoverable from the corpus.
- **Three Strict Epistemic States**:
  - `SUPPORTED` / `RECOMMENDATION`: 100% of branch conditions verified with verbatim PDF citations.
  - `MISSING_PRODUCT_INFO`: Insufficient technical parameters; generates clarifying questions for the user without leaking legal jargon.
  - `INSUFFICIENT_LEGAL_EVIDENCE`: Corpus gap; abstains cleanly and logs diagnostic gaps without guessing.

---

## 📊 Empirical Benchmarks

Evaluated on **1,272 Dev queries** and **318 independent Test queries** spanning the most legally intricate tariff sections: **Section XIV** (Ch.71: Jewelry/Precious Metals), **Section XVI** (Ch.84–85: Machinery/Electronics), and **Section XVII** (Ch.87: Vehicles).

### HS Code Shortlist Performance (188 Independent Test Queries)

| Tariff Domain | Queries | Hit@1 | Recall@5 | Recall@10 | MRR@10 |
|---|:---:|:---:|:---:|:---:|:---:|
| **Section XIV** (Ch. 71) | 49 | 51.0% | 91.8% | 98.0% | 0.6938 |
| **Section XVI** (Ch. 84, 85) | 85 | **81.2%** | **94.1%** | **98.8%** | **0.8696** |
| **Section XVII** (Ch. 87) | 54 | 63.0% | 83.3% | 94.4% | 0.7286 |
| **Total Test Benchmark** | **188** | **68.1%** | **90.4%** | **97.3%** | **0.7833** |

### Legal Statutory QA Performance (130 Independent Test Queries)

| Metric | Score | Target |
|---|:---:|:---:|
| **Top-10 Primary Statutory Coverage** | **93.1%** (121 / 130) | >= 90.0% |
| **Legal MRR@10** | **0.7675** | >= 0.7500 |
| **Extended Package Evidence Coverage** | **94.6%** (123 / 130) | >= 92.0% |

---

## 🛠️ Tech Stack

| Component | Technology | Role |
|---|---|---|
| **Host ERP & Copilot UI** | `Frappe Framework` / `ERPNext v15` + `MariaDB` | Trade Cases, customs/cost/warehouse workflows, RBAC, session memory, & real-time WebSocket Copilot |
| **Tier-0 Router** | `Quyet-1.0-Small` (`ai-router-service:8002`) | Fast local intent, turn-action, and sub-tool routing |
| **Multi-Agent Engine** | `FastAPI` + `Pydantic v2` (`ai-agent-service:8003`) | 8 specialized ERP/compliance agents, thread-safe parallel synthesis, & prompt governance |
| **Vector DB & Graph** | PostgreSQL 17 + `pgvector` + `Apache AGE` | Dense/Sparse vector index, snapshot registry, & Cypher legal hierarchy graph |
| **Embeddings & Lexical** | `BAAI/bge-m3` + `BM25Okapi` + PG `tsvector` | 1024-dim dense vectors, learned sparse weights, & context BM25/FTS |
| **Neural Rerankers** | `BGE-reranker-v2-m3` ➔ `Qwen3-Reranker-0.6B` | Two-stage cascade cross-encoder (`ai-rag-service:8001`) |
| **LLM Gateway & Cache** | `CLIProxyAPI` (`Groq` fallback) + `Redis` | Multi-tier model pooling (`fast` / `balanced` / `deep`), snapshot-keyed query caching, & action locks |

---
*Developed by **Kim Khanh (Kian) Cap**.*
