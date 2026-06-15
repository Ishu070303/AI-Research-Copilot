"""Pydantic schemas for workflow progress responses."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class WorkflowStepResponse(BaseModel):
    step_name: str
    status: str
    output: Optional[dict] = None
    error: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ProgressResponse(BaseModel):
    session_id: str
    session_status: str
    current_step: Optional[str] = None
    steps: list[WorkflowStepResponse] = []


class RunResponse(BaseModel):
    session_id: str
    message: str


class CancelResponse(BaseModel):
    session_id: str
    message: str
