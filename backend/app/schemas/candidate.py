
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class CandidateCreate(BaseModel):
    first_name: str = Field(min_length=2, max_length=100)
    last_name: str | None = Field(default=None, max_length=100)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=20)
    address: str | None = None


class CandidateUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=2, max_length=100)
    last_name: str | None = Field(default=None, max_length=100)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=20)
    address: str | None = None


class CandidateSkillCreate(BaseModel):
    skill_id: int
    experience_years: Decimal = Field(default=Decimal("0"), ge=0, le=99.9)
    proficiency_level: str | None = Field(default=None, max_length=30)



class CandidateSkillDetail(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)


class CandidateSkillResponse(BaseModel):
    id: int
    skill_id: int
    experience_years: Decimal
    proficiency_level: str | None
    skill: CandidateSkillDetail

    model_config = ConfigDict(from_attributes=True)


    
class CandidateCVResponse(BaseModel):
    id: int
    file_name: str
    file_type: str | None
    uploaded_at: datetime
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class CandidateResponse(BaseModel):
    id: int
    first_name: str
    last_name: str | None
    email: EmailStr
    phone: str | None
    address: str | None
    created_at: datetime
    updated_at: datetime
    cvs: list[CandidateCVResponse] = Field(default_factory=list)
    candidate_skills: list[CandidateSkillResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
