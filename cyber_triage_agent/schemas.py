from __future__ import annotations

from typing import Literal, TypedDict

from pydantic import BaseModel, Field


Severity = Literal["low", "medium", "high", "critical"]
Disposition = Literal["benign", "suspicious", "confirmed_incident", "needs_human_review"]


class Incident(BaseModel):
    id: str = Field(default="ad-hoc")
    title: str
    description: str
    source: str = Field(default="manual")
    asset: str | None = None
    observables: list[str] = Field(default_factory=list)
    user: str | None = None


class KnowledgeHit(BaseModel):
    id: str
    title: str
    category: str
    severity_hint: Severity
    score: float
    guidance: list[str]


class TriageResult(BaseModel):
    incident_id: str
    title: str
    disposition: Disposition
    category: str
    severity: Severity
    confidence: float = Field(ge=0.0, le=1.0)
    rationale: list[str]
    immediate_actions: list[str]
    escalation: str
    relevant_knowledge: list[KnowledgeHit]
    report: str


class TriageState(TypedDict, total=False):
    incident: Incident
    knowledge: list[KnowledgeHit]
    category: str
    disposition: Disposition
    severity: Severity
    confidence: float
    rationale: list[str]
    immediate_actions: list[str]
    escalation: str
    report: str
    result: TriageResult
