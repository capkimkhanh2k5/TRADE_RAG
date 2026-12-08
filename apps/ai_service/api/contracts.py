"""Versioned HTTP API v1 Pydantic contracts for ai-agent-service."""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class AgentMeta(BaseModel):
    model: str = ""
    provider: str = ""
    elapsed_ms: float = 0.0
    fallback_used: bool = False


class BusinessConstraints(BaseModel):
    available_allocation_rules: List[str] = Field(default_factory=list)
    allowed_departments: List[str] = Field(default_factory=list)
    exception_ids: List[str] = Field(default_factory=list)
    responsibilities: Dict[str, List[str]] = Field(default_factory=dict)


class BusinessAnalyzeRequest(BaseModel):
    contract_version: Literal["v1"] = "v1"
    task: Literal["cost", "warehouse", "exception"]
    case_status: str = "Active"
    document: Optional[str] = None
    erp_facts: Dict[str, Any] = Field(default_factory=dict)
    constraints: BusinessConstraints = Field(default_factory=BusinessConstraints)


class BusinessAnalyzeResponse(BaseModel):
    contract_version: Literal["v1"] = "v1"
    ok: bool
    analysis_markdown: str = ""
    analysis_html: str = ""
    allocation_options: List[Dict[str, Any]] = Field(default_factory=list)
    handling_draft: str = ""
    work_items: List[Dict[str, Any]] = Field(default_factory=list)
    meta: AgentMeta = Field(default_factory=AgentMeta)
    error: str = ""


class CaseDigestRequest(BaseModel):
    contract_version: Literal["v1"] = "v1"
    overview: Dict[str, Any] = Field(default_factory=dict)


class CaseDigestResponse(BaseModel):
    contract_version: Literal["v1"] = "v1"
    ok: bool = True
    summary: str = ""
    source: str = "rule_fallback"
    payload_hash: str = ""
    generated_at: str = ""
    meta: AgentMeta = Field(default_factory=AgentMeta)


class CaseOnboardingRequest(BaseModel):
    contract_version: Literal["v1"] = "v1"
    raw_text: str = Field(..., min_length=1)


class CaseOnboardingResponse(BaseModel):
    contract_version: Literal["v1"] = "v1"
    ok: bool
    fields: Dict[str, Any] = Field(default_factory=dict)
    source: str = "llm"
    error: str = ""
    meta: AgentMeta = Field(default_factory=AgentMeta)


class DocumentOcrRequest(BaseModel):
    contract_version: Literal["v1"] = "v1"
    text: str = Field(..., min_length=1)
    doc_code: str = ""


class DocumentOcrResponse(BaseModel):
    contract_version: Literal["v1"] = "v1"
    ok: bool
    rejected: bool = False
    data: Dict[str, Any] = Field(default_factory=dict)
    error: str = ""
    meta: AgentMeta = Field(default_factory=AgentMeta)


class ChatSynthesizeRequest(BaseModel):
    contract_version: Literal["v1"] = "v1"
    branch: Literal["DIRECT_CHAT", "ERP_DATA", "HYBRID_ERP_RAG", "MULTI_AGENT"]
    query: str = Field(..., min_length=1)
    erp_facts: Optional[Dict[str, Any]] = None
    deep_rag_result: Optional[Dict[str, Any]] = None
    specialist_reports: Optional[List[Dict[str, Any]]] = None
    sliding_window: List[Dict[str, str]] = Field(default_factory=list)


class ChatSynthesizeResponse(BaseModel):
    contract_version: Literal["v1"] = "v1"
    ok: bool
    content_markdown: str = ""
    content_html: str = ""
    error: str = ""
    meta: AgentMeta = Field(default_factory=AgentMeta)


class RouterGateRequest(BaseModel):
    contract_version: Literal["v1"] = "v1"
    message: str = Field(..., min_length=1)
    case_id: Optional[str] = None
    working_state: Dict[str, Any] = Field(default_factory=dict)
    recent_turns: List[Dict[str, str]] = Field(default_factory=list)
    forced_action: Optional[str] = None


class RouterGateResponse(BaseModel):
    contract_version: Literal["v1"] = "v1"
    ok: bool
    result: Optional[Dict[str, Any]] = None
    error: str = ""
    meta: AgentMeta = Field(default_factory=AgentMeta)


class HsRerankRequest(BaseModel):
    contract_version: Literal["v1"] = "v1"
    raw_query: str = Field(..., min_length=1)
    candidates: List[Dict[str, Any]] = Field(default_factory=list)
    legal_notes: List[Dict[str, Any]] = Field(default_factory=list)


class HsRerankResponse(BaseModel):
    contract_version: Literal["v1"] = "v1"
    ok: bool
    result: Optional[Dict[str, Any]] = None
    error: str = ""
    meta: AgentMeta = Field(default_factory=AgentMeta)


class HsCompareRequest(BaseModel):
    contract_version: Literal["v1"] = "v1"
    product_query: str = ""
    recommended_hs_code: str = ""
    legal_summary: str = ""
    candidates_8_digit: List[Dict[str, Any]] = Field(default_factory=list)


class HsCompareResponse(BaseModel):
    contract_version: Literal["v1"] = "v1"
    ok: bool
    items: Dict[str, Dict[str, str]] = Field(default_factory=dict)
    error: str = ""
    meta: AgentMeta = Field(default_factory=AgentMeta)


class AnalyticsPlanRequest(BaseModel):
    contract_version: Literal["v1"] = "v1"
    question: str = Field(..., min_length=1)
    today_iso: str = ""


class AnalyticsPlanResponse(BaseModel):
    contract_version: Literal["v1"] = "v1"
    ok: bool
    query_plan: Dict[str, Any] = Field(default_factory=dict)
    error: str = ""
    meta: AgentMeta = Field(default_factory=AgentMeta)


class AnalyticsSummarizeRequest(BaseModel):
    contract_version: Literal["v1"] = "v1"
    question: str = Field(..., min_length=1)
    query_plan: Dict[str, Any] = Field(default_factory=dict)
    rows: List[Dict[str, Any]] = Field(default_factory=list)
    summary_stats: Dict[str, Any] = Field(default_factory=dict)


class AnalyticsSummarizeResponse(BaseModel):
    contract_version: Literal["v1"] = "v1"
    ok: bool
    summary_markdown: str = ""
    summary_html: str = ""
    fallback_used: bool = False
    error: str = ""
    meta: AgentMeta = Field(default_factory=AgentMeta)


class TrackingAnalyzeRequest(BaseModel):
    contract_version: Literal["v1"] = "v1"
    shipment_facts: Dict[str, Any] = Field(default_factory=dict)


class TrackingAnalyzeResponse(BaseModel):
    contract_version: Literal["v1"] = "v1"
    ok: bool
    analysis_markdown: str = ""
    analysis_html: str = ""
    risk_summary: str = ""
    recommended_actions: List[Dict[str, str]] = Field(default_factory=list)
    partner_message_draft: str = ""
    error: str = ""
    meta: AgentMeta = Field(default_factory=AgentMeta)


class CostInvoiceParseRequest(BaseModel):
    contract_version: Literal["v1"] = "v1"
    invoice_text: str = Field(..., min_length=1)
    default_currency: str = "USD"


class CostInvoiceParseResponse(BaseModel):
    contract_version: Literal["v1"] = "v1"
    ok: bool
    invoice_number: str = ""
    invoice_date: str = ""
    service_provider: str = ""
    currency: str = "USD"
    items: List[Dict[str, Any]] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    error: str = ""
    meta: AgentMeta = Field(default_factory=AgentMeta)


class DocumentChecklistAdviseRequest(BaseModel):
    contract_version: Literal["v1"] = "v1"
    case_facts: Dict[str, Any] = Field(default_factory=dict)


class DocumentChecklistAdviseResponse(BaseModel):
    contract_version: Literal["v1"] = "v1"
    ok: bool
    summary_markdown: str = ""
    summary_html: str = ""
    missing_or_recommended: List[Dict[str, str]] = Field(default_factory=list)
    compliance_notes: List[str] = Field(default_factory=list)
    error: str = ""
    meta: AgentMeta = Field(default_factory=AgentMeta)


class CustomsDescriptionDraftRequest(BaseModel):
    contract_version: Literal["v1"] = "v1"
    items: List[Dict[str, Any]] = Field(default_factory=list)
    trade_type: str = "Import"


class CustomsDescriptionDraftResponse(BaseModel):
    contract_version: Literal["v1"] = "v1"
    ok: bool
    items: List[Dict[str, Any]] = Field(default_factory=list)
    compliance_reminder: str = ""
    error: str = ""
    meta: AgentMeta = Field(default_factory=AgentMeta)
