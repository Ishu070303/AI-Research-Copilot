"""Pydantic request/response models for sessions."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, HttpUrl, field_validator


class SessionCreate(BaseModel):
    company_name: str
    website: str
    objective: str

    @field_validator("company_name", "objective")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("must not be blank")
        return v.strip()


class ReportSections(BaseModel):
    """Mirrors the required report sections."""
    company_overview: str = ""
    products_and_services: str = ""
    target_customers: str = ""
    business_signals: str = ""
    risks_and_challenges: str = ""
    suggested_discovery_questions: list[str] = []
    suggested_outreach_strategy: str = ""
    unknowns: list[str] = []
    sources: list[str] = []


class SessionResponse(BaseModel):
    id: str
    company_name: str
    website: str
    objective: str
    status: str
    created_at: datetime
    updated_at: datetime
    report: Optional[ReportSections] = None

    model_config = {"from_attributes": True}


class SessionListResponse(BaseModel):
    sessions: list[SessionResponse]
    total: int
