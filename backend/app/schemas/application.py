
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ApplicationCreate(BaseModel):
    candidate_id: int
    position_id: int
    cv_id: int | None = None


class ApplicationStatusUpdate(BaseModel):
    status: str = Field(min_length=2, max_length=30)


class ApplicationResponse(BaseModel):
    id: int
    candidate_id: int
    position_id: int
    cv_id: int | None
    applied_at: datetime
    current_status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ApplicationStatusHistoryResponse(BaseModel):
    id: int
    old_status: str | None
    new_status: str
    changed_by: int
    changed_at: datetime

    model_config = ConfigDict(from_attributes=True)
