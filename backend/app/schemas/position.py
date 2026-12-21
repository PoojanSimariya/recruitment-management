
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PositionSkillCreate(BaseModel):
    skill_id: int
    required_level: str | None = Field(default=None, max_length=30)
    is_mandatory: bool = True


class PositionReviewerCreate(BaseModel):
    reviewer_id: int


class PositionCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    description: str = Field(min_length=10)
    department: str | None = Field(default=None, max_length=100)
    location: str | None = Field(default=None, max_length=150)
    employment_type: str = Field(max_length=50)
    openings: int = Field(default=1, gt=0)
    skills: list[PositionSkillCreate] = Field(default_factory=list)
    reviewer_ids: list[int] = Field(default_factory=list)


class PositionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = Field(default=None, min_length=10)
    department: str | None = Field(default=None, max_length=100)
    location: str | None = Field(default=None, max_length=150)
    employment_type: str | None = Field(default=None, max_length=50)
    openings: int | None = Field(default=None, gt=0)


class SkillCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = None


class SkillResponse(BaseModel):
    id: int
    name: str
    description: str | None

    model_config = ConfigDict(from_attributes=True)


class PositionSkillResponse(BaseModel):
    id: int
    skill: SkillResponse
    required_level: str | None
    is_mandatory: bool

    model_config = ConfigDict(from_attributes=True)


class ReviewerResponse(BaseModel):
    id: int
    full_name: str
    email: str

    model_config = ConfigDict(from_attributes=True)


class PositionReviewerResponse(BaseModel):
    id: int
    reviewer: ReviewerResponse

    model_config = ConfigDict(from_attributes=True)


class PositionResponse(BaseModel):
    id: int
    title: str
    description: str
    department: str | None
    location: str | None
    employment_type: str
    openings: int
    status: str
    created_by: int
    created_at: datetime
    updated_at: datetime
    position_skills: list[PositionSkillResponse]
    position_reviewers: list[PositionReviewerResponse]

    model_config = ConfigDict(from_attributes=True)


class PositionStatusUpdate(BaseModel):
    status: str


class PositionStatusHistoryResponse(BaseModel):
    id: int
    old_status: str | None
    new_status: str
    changed_by: int
    changed_at: datetime

    model_config = ConfigDict(from_attributes=True)