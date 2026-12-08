"""FastAPI entrypoint for ai-agent-service (:8003)."""

from __future__ import annotations

import logging
from typing import Any, Dict

from fastapi import Depends, FastAPI

from ai_agent.analytics_agent import plan_nlq_query, summarize_nlq_results
from ai_agent.case_agent import generate_digest, parse_contract_text
from ai_agent.costing_agent import analyze_cost, parse_cost_invoice
from ai_agent.document_agent import advise_document_checklist, extract_entities
from ai_agent.exception_agent import analyze_exception
from ai_agent.orchestrator import (
    compare_hs_candidates,
    draft_customs_descriptions,
    evaluate_router_gate,
    rerank_hs_candidates,
    synthesize_chat,
)
from ai_agent.tracking_agent import analyze_tracking_risk
from ai_agent.warehouse_agent import analyze_warehouse
from core.settings import TASK_PROFILES, get_service_settings, resolve_task_models

from .auth import verify_internal_token
from .contracts import (
    AnalyticsPlanRequest,
    AnalyticsPlanResponse,
    AnalyticsSummarizeRequest,
    AnalyticsSummarizeResponse,
    BusinessAnalyzeRequest,
    BusinessAnalyzeResponse,
    CaseDigestRequest,
    CaseDigestResponse,
    CaseOnboardingRequest,
    CaseOnboardingResponse,
    ChatSynthesizeRequest,
    ChatSynthesizeResponse,
    CostInvoiceParseRequest,
    CostInvoiceParseResponse,
    CustomsDescriptionDraftRequest,
    CustomsDescriptionDraftResponse,
    DocumentChecklistAdviseRequest,
    DocumentChecklistAdviseResponse,
    DocumentOcrRequest,
    DocumentOcrResponse,
    HsCompareRequest,
    HsCompareResponse,
    HsRerankRequest,
    HsRerankResponse,
    RouterGateRequest,
    RouterGateResponse,
    TrackingAnalyzeRequest,
    TrackingAnalyzeResponse,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

app = FastAPI(title="Logistics AI Agent Service", version="1.0.0")


@app.get("/health")
def health() -> Dict[str, Any]:
    """Unauthenticated liveness/readiness check."""
    settings = get_service_settings()
    tiers = {
        task: {
            "tier": resolve_task_models(task)["tier"],
            "models": resolve_task_models(task)["cliproxy_models"],
        }
        for task in TASK_PROFILES
    }
    return {
        "status": "ok",
        "service": "ai-agent-service",
        "contract_version": "v1",
        "cliproxy_configured": bool(settings.cliproxy_api_key),
        "groq_keys_count": len(settings.groq_api_keys),
        "default_deadline_s": settings.default_total_deadline_s,
        "tasks": tiers,
    }


@app.get("/v1/ping", dependencies=[Depends(verify_internal_token)])
def v1_ping() -> Dict[str, Any]:
    """Authenticated v1 check endpoint."""
    return {"ok": True, "contract_version": "v1"}


@app.post(
    "/v1/business/analyze",
    response_model=BusinessAnalyzeResponse,
    dependencies=[Depends(verify_internal_token)],
)
def business_analyze(req: BusinessAnalyzeRequest) -> Dict[str, Any]:
    """Run M4 (cost), M5 (warehouse), or M6 (exception) analysis agent."""
    if req.task == "cost":
        return analyze_cost(
            req.erp_facts,
            available_allocation_rules=req.constraints.available_allocation_rules,
            case_status=req.case_status,
        )
    if req.task == "warehouse":
        return analyze_warehouse(
            req.erp_facts,
            allowed_departments=req.constraints.allowed_departments,
            exception_ids=req.constraints.exception_ids,
            responsibilities=req.constraints.responsibilities,
            case_status=req.case_status,
        )
    return analyze_exception(
        req.erp_facts,
        allowed_departments=req.constraints.allowed_departments,
        exception_ids=req.constraints.exception_ids,
        responsibilities=req.constraints.responsibilities,
        case_status=req.case_status,
    )


@app.post(
    "/v1/case/digest",
    response_model=CaseDigestResponse,
    dependencies=[Depends(verify_internal_token)],
)
def case_digest(req: CaseDigestRequest) -> Dict[str, Any]:
    """Generate M1 Executive Case Digest v5 (+ deterministic rule fallback)."""
    return generate_digest(req.overview)


@app.post(
    "/v1/case/onboarding",
    response_model=CaseOnboardingResponse,
    dependencies=[Depends(verify_internal_token)],
)
def case_onboarding(req: CaseOnboardingRequest) -> Dict[str, Any]:
    """Extract Trade Case onboarding fields from contract/PO text."""
    return parse_contract_text(req.raw_text)


@app.post(
    "/v1/document/ocr",
    response_model=DocumentOcrResponse,
    dependencies=[Depends(verify_internal_token)],
)
def document_ocr(req: DocumentOcrRequest) -> Dict[str, Any]:
    """Extract shipping/commercial entities from Invoice/PL/BL text."""
    return extract_entities(req.text, doc_code=req.doc_code)


@app.post(
    "/v1/chat/synthesize",
    response_model=ChatSynthesizeResponse,
    dependencies=[Depends(verify_internal_token)],
)
def chat_synthesize(req: ChatSynthesizeRequest) -> Dict[str, Any]:
    """Synthesize Copilot response for DIRECT_CHAT, ERP_DATA, MULTI_AGENT, or HYBRID_ERP_RAG."""
    return synthesize_chat(
        branch=req.branch,
        query=req.query,
        erp_facts=req.erp_facts,
        deep_rag_result=req.deep_rag_result,
        specialist_reports=req.specialist_reports,
        sliding_window=req.sliding_window,
    )


@app.post(
    "/v1/router/gate",
    response_model=RouterGateResponse,
    dependencies=[Depends(verify_internal_token)],
)
def router_gate(req: RouterGateRequest) -> Dict[str, Any]:
    """Run LLM Confidence Gate fallback for ambiguous routing."""
    return evaluate_router_gate(
        message=req.message,
        case_id=req.case_id,
        working_state=req.working_state,
        recent_turns=req.recent_turns,
        forced_action=req.forced_action,
    )


@app.post(
    "/v1/hs/rerank",
    response_model=HsRerankResponse,
    dependencies=[Depends(verify_internal_token)],
)
def hs_rerank(req: HsRerankRequest) -> Dict[str, Any]:
    """Bounded HS code rerank + GIR explanation across retrieved candidates."""
    return rerank_hs_candidates(
        raw_query=req.raw_query,
        candidates=req.candidates,
        legal_notes=req.legal_notes,
    )


@app.post(
    "/v1/hs/compare",
    response_model=HsCompareResponse,
    dependencies=[Depends(verify_internal_token)],
)
def hs_compare(req: HsCompareRequest) -> Dict[str, Any]:
    """Compare 8-digit HS candidates using hierarchy and sibling exclusions."""
    return compare_hs_candidates(
        product_query=req.product_query,
        recommended_hs_code=req.recommended_hs_code,
        legal_summary=req.legal_summary,
        candidates_8_digit=req.candidates_8_digit,
    )


@app.post(
    "/v1/analytics/plan",
    response_model=AnalyticsPlanResponse,
    dependencies=[Depends(verify_internal_token)],
)
def analytics_plan(req: AnalyticsPlanRequest) -> Dict[str, Any]:
    """Generate a strictly whitelisted read-only ORM query plan from natural language."""
    return plan_nlq_query(req.question, today_iso=req.today_iso)


@app.post(
    "/v1/analytics/summarize",
    response_model=AnalyticsSummarizeResponse,
    dependencies=[Depends(verify_internal_token)],
)
def analytics_summarize(req: AnalyticsSummarizeRequest) -> Dict[str, Any]:
    """Summarize safe multi-case ORM query results into Vietnamese Markdown and safe HTML."""
    return summarize_nlq_results(
        question=req.question,
        query_plan=req.query_plan,
        rows=req.rows,
        summary_stats=req.summary_stats,
    )


@app.post(
    "/v1/tracking/analyze",
    response_model=TrackingAnalyzeResponse,
    dependencies=[Depends(verify_internal_token)],
)
def tracking_analyze(req: TrackingAnalyzeRequest) -> Dict[str, Any]:
    """Run Control Tower Shipment Risk & DEM/DET advisory agent."""
    return analyze_tracking_risk(req.shipment_facts)


@app.post(
    "/v1/cost/parse-invoice",
    response_model=CostInvoiceParseResponse,
    dependencies=[Depends(verify_internal_token)],
)
def cost_parse_invoice(req: CostInvoiceParseRequest) -> Dict[str, Any]:
    """Extract draft Trade Cost Item rows from freight/local-charges invoice text."""
    return parse_cost_invoice(req.invoice_text, default_currency=req.default_currency)


@app.post(
    "/v1/document/checklist-advise",
    response_model=DocumentChecklistAdviseResponse,
    dependencies=[Depends(verify_internal_token)],
)
def document_checklist_advise(req: DocumentChecklistAdviseRequest) -> Dict[str, Any]:
    """Advise missing or conditional trade documents from Trade Case and Incoterms."""
    return advise_document_checklist(req.case_facts)


@app.post(
    "/v1/customs/draft-description",
    response_model=CustomsDescriptionDraftResponse,
    dependencies=[Depends(verify_internal_token)],
)
def customs_draft_description(req: CustomsDescriptionDraftRequest) -> Dict[str, Any]:
    """Standardize commercial item names into VN customs declaration draft descriptions."""
    return draft_customs_descriptions(req.items, trade_type=req.trade_type)
