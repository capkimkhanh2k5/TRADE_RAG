"""Strict Pydantic schema for M5 Warehouse AI output."""

from __future__ import annotations

from typing import List, Literal

from pydantic import BaseModel, ConfigDict, Field


class WarehouseWorkItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    exception_id: str
    department: str
    action_title: str
    notes: str = ""
    priority: Literal["Low", "Medium", "High", "Urgent"] = "Medium"


class WarehouseAnalysisOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    analysis: str = Field(..., min_length=1)
    handling_draft: str = ""
    work_items: List[WarehouseWorkItem] = Field(default_factory=list)
