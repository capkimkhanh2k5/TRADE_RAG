"""FastAPI entrypoint for ai-agent-service (:8003)."""

from __future__ import annotations

import logging
from typing import Any, Dict

from fastapi import Depends, FastAPI

from ai_agent.costing_agent import analyze_cost
from ai_agent.exception_agent import analyze_exception
from ai_agent.warehouse_agent import analyze_warehouse
from core.settings import TASK_PROFILES, get_service_settings, resolve_task_models

from .auth import verify_internal_token
from .contracts import BusinessAnalyzeRequest, BusinessAnalyzeResponse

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
