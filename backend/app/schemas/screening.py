
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ScreeningSkillAssessmentCreate(BaseModel):
    skill_id: int
    experience_years: Decimal | None = Field(default=None, ge=0, le=99.9)
    rating: Decimal | None = Field(default=None, ge=0, le=5)
    remarks: str | None = None


class ScreeningReviewCreate(BaseModel):
    overall_rating: Decimal | None = Field(default=None, ge=0, le=5)
    recommendation: str = Field(min_length=2, max_length=30)
    remarks: str | None = None
    skill_assessments: list[ScreeningSkillAssessmentCreate] = Field(
        default_factory=list
    )

    @model_validator(mode="after")
    def validate_recommendation(self):
        allowed = {"Shortlisted", "Rejected", "Further Review"}

        if self.recommendation not in allowed:
            raise ValueError(
                f"Recommendation must be one of: {', '.join(sorted(allowed))}"
            )

        skill_ids = [
            assessment.skill_id for assessment in self.skill_assessments
        ]

        if len(skill_ids) != len(set(skill_ids)):
            raise ValueError("Duplicate skill assessments are not allowed.")

        return self


class ScreeningSkillAssessmentResponse(BaseModel):
    id: int
    skill_id: int
    experience_years: Decimal | None
    rating: Decimal | None
    remarks: str | None

    model_config = ConfigDict(from_attributes=True)


class ScreeningReviewResponse(BaseModel):
    id: int
    application_id: int
    reviewer_id: int
    overall_rating: Decimal | None
    recommendation: str | None
    remarks: str | None
    reviewed_at: datetime
    skill_assessments: list[ScreeningSkillAssessmentResponse] = Field(
        default_factory=list
    )

    model_config = ConfigDict(from_attributes=True)
