
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class PositionRoundCreate(BaseModel):
    round_name: str = Field(min_length=2, max_length=100)
    round_order: int = Field(gt=0)
    description: str | None = None


class PositionRoundResponse(BaseModel):
    id: int
    position_id: int
    round_name: str
    round_order: int
    description: str | None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class ApplicationRoundResponse(BaseModel):
    id: int
    application_id: int
    source_round_id: int | None
    round_name: str
    round_order: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class InterviewCreate(BaseModel):
    application_round_id: int
    scheduled_at: datetime
    duration_minutes: int = Field(gt=0, le=600)
    meeting_link: str | None = None
    interview_mode: str = Field(min_length=2, max_length=30)


class InterviewStatusUpdate(BaseModel):
    status: str


class InterviewResponse(BaseModel):
    id: int
    application_round_id: int
    scheduled_at: datetime
    duration_minutes: int
    meeting_link: str | None
    interview_mode: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class InterviewPanelCreate(BaseModel):
    interviewer_ids: list[int] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_unique_interviewers(self):
        if len(self.interviewer_ids) != len(set(self.interviewer_ids)):
            raise ValueError("Duplicate interviewers are not allowed.")
        return self


class FeedbackRatingCreate(BaseModel):
    skill_id: int
    rating: Decimal = Field(ge=0, le=5)
    remarks: str | None = None


class InterviewFeedbackCreate(BaseModel):
    overall_rating: Decimal | None = Field(default=None, ge=0, le=5)
    recommendation: str = Field(min_length=2, max_length=30)
    comments: str | None = None
    ratings: list[FeedbackRatingCreate] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_feedback(self):
        allowed = {"Selected", "Rejected", "Further Review"}

        if self.recommendation not in allowed:
            raise ValueError(
                f"Recommendation must be one of: {', '.join(sorted(allowed))}"
            )

        skill_ids = [rating.skill_id for rating in self.ratings]

        if len(skill_ids) != len(set(skill_ids)):
            raise ValueError("Duplicate skill ratings are not allowed.")

        return self


class FeedbackRatingResponse(BaseModel):
    id: int
    skill_id: int
    rating: Decimal
    remarks: str | None

    model_config = ConfigDict(from_attributes=True)


class InterviewFeedbackResponse(BaseModel):
    id: int
    interview_id: int
    interviewer_id: int
    overall_rating: Decimal | None
    recommendation: str
    comments: str | None
    submitted_at: datetime
    ratings: list[FeedbackRatingResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
