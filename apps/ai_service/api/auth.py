"""Internal service token authentication dependency."""

from __future__ import annotations

import hmac
from typing import Optional

from fastapi import Header, HTTPException

from core.settings import get_service_settings


def verify_internal_token(x_ai_agent_token: Optional[str] = Header(default=None)) -> None:
    """Validate internal shared token using constant-time comparison."""
    expected = get_service_settings().service_token
    provided = (x_ai_agent_token or "").strip()
    if not expected or not provided or not hmac.compare_digest(provided, expected):
        raise HTTPException(status_code=401, detail="Unauthorized internal AI service token")
