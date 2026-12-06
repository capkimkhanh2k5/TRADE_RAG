"""Strict Pydantic schema for M4 Costing AI output."""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field


class AllocationOption(BaseModel):
    model_config = ConfigDict(extra="forbid")
    rule: str
    reason: str = ""


class CostAnalysisOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    analysis: str = Field(..., min_length=1)
    allocation_options: List[AllocationOption] = Field(default_factory=list)
