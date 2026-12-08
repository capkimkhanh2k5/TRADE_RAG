"""Strict Pydantic schema for Control Tower Shipment Risk & DEM/DET Advisor."""

from __future__ import annotations

from typing import List, Literal

from pydantic import BaseModel, Field


class TrackingActionItem(BaseModel):
    title: str
    owner_role: str
    urgency: Literal["Low", "Medium", "High", "Urgent"] = "Medium"
    rationale: str


class TrackingAnalysisOutput(BaseModel):
    analysis: str
    risk_summary: str
    recommended_actions: List[TrackingActionItem] = Field(default_factory=list)
    partner_message_draft: str = ""
