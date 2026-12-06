"""FastAPI entrypoint for ai-agent-service (:8003)."""

from __future__ import annotations

import logging
from typing import Any, Dict

from fastapi import Depends, FastAPI

from core.settings import TASK_PROFILES, get_service_settings, resolve_task_models

from .auth import verify_internal_token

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
