from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


class OpportunityLot(BaseModel):
    id: str
    title: str
    description: str | None = None
    estimated_value: str | None = None
    cpv_codes: list[str] = Field(default_factory=list)


class ScoreReason(BaseModel):
    label: str
    strength: Literal["strong", "medium", "weak"] = "medium"


class ScoreDimensions(BaseModel):
    expertise_fit: int = Field(ge=0, le=100)
    impact_alignment: int = Field(ge=0, le=100)
    actionability: int = Field(ge=0, le=100)
    urgency: int = Field(ge=0, le=100)


class Opportunity(BaseModel):
    id: str
    title: str
    description: str | None = None
    buyer: str
    publication_date: date
    submission_deadline: datetime
    days_remaining: int
    departments: list[str] = Field(default_factory=list)
    location: str | None = None
    contract_type: str | None = None
    procedure_type: str | None = None
    descriptors: list[str] = Field(default_factory=list)
    cpv_codes: list[str] = Field(default_factory=list)
    procurement_criteria: list[str] = Field(default_factory=list)
    lots: list[OpportunityLot] = Field(default_factory=list)
    duration: str | None = None
    estimated_value: str | None = None
    eu_funded: bool | None = None
    sme_suitable: bool | None = None
    source_url: str
    procurement_document_url: str | None = None
    score_dimensions: ScoreDimensions = Field(
        default_factory=lambda: ScoreDimensions(
            expertise_fit=0, impact_alignment=0, actionability=0, urgency=0
        )
    )
    impact_confidence: Literal["low", "medium", "high"] = "low"
    score_reasons: list[ScoreReason] = Field(default_factory=list)
    score_penalties: list[ScoreReason] = Field(default_factory=list)
    concerns: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)


class RankingWeights(BaseModel):
    expertise_fit: float
    impact_alignment: float
    actionability: float
    urgency: float


class OpportunitiesResponse(BaseModel):
    opportunities: list[Opportunity]
    candidate_count: int
    returned_count: int
    retrieved_at: datetime
    source: str = "BOAMP"
    upstream_warning: str | None = None
    default_ranking_weights: RankingWeights


class AIAnalysis(BaseModel):
    summary: str
    expertise_evidence: str
    impact_evidence: str
    risks: str
    review_questions: list[str]
    confidence: Literal["low", "medium", "high"]
