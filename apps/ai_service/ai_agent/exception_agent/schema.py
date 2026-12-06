"""Strict Pydantic schema for M6 Exception AI output."""

from __future__ import annotations

from typing import List, Literal

from pydantic import BaseModel, ConfigDict, Field


class ExceptionWorkItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    exception_id: str
    department: str
    action_title: str
    notes: str = ""
    priority: Literal["Low", "Medium", "High", "Urgent"] = "Medium"


class ExceptionAnalysisOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    analysis: str = Field(..., min_length=1)
    work_items: List[ExceptionWorkItem] = Field(default_factory=list)
