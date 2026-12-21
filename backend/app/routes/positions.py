
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.schemas.position import PositionStatusHistoryResponse

from app.core.dependencies import require_role
from app.database.connection import get_db
from app.schemas.position import (
    PositionCreate,
    PositionUpdate,
    PositionResponse,
    PositionStatusUpdate,
    PositionSkillCreate,
    PositionReviewerCreate,
    SkillCreate,
    SkillResponse,
)
from app.services import position_service


router = APIRouter(prefix="/positions", tags=["Position Management"])

admin_required = require_role("admin")


@router.post(
    "",
    response_model=PositionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_position(
    position_data: PositionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(admin_required),
):
    return position_service.create_position(
        db,
        position_data,
        current_user.id,
    )


@router.get("", response_model=list[PositionResponse])
def get_positions(
    db: Session = Depends(get_db),
    current_user=Depends(admin_required),
):
    return position_service.get_positions(db)


@router.get("/{position_id}", response_model=PositionResponse)
def get_position(
    position_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(admin_required),
):
    return position_service.get_position(db, position_id)


@router.patch("/{position_id}", response_model=PositionResponse)
def update_position(
    position_id: int,
    position_data: PositionUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(admin_required),
):
    return position_service.update_position(
        db,
        position_id,
        position_data,
    )


@router.patch(
    "/{position_id}/status",
    response_model=PositionResponse,
)
def update_position_status(
    position_id: int,
    status_data: PositionStatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(admin_required),
):
    return position_service.change_position_status(
        db,
        position_id,
        status_data.status,
        current_user.id,
    )


@router.post(
    "/skills",
    response_model=SkillResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_skill(
    skill_data: SkillCreate,
    db: Session = Depends(get_db),
    current_user=Depends(admin_required),
):
    return position_service.create_skill(db, skill_data)


@router.post(
    "/{position_id}/skills",
    response_model=PositionResponse,
)
def assign_skill(
    position_id: int,
    skill_data: PositionSkillCreate,
    db: Session = Depends(get_db),
    current_user=Depends(admin_required),
):
    return position_service.assign_skill(
        db,
        position_id,
        skill_data.skill_id,
        skill_data.required_level,
        skill_data.is_mandatory,
    )


@router.post(
    "/{position_id}/reviewers",
    response_model=PositionResponse,
)
def assign_reviewer(
    position_id: int,
    reviewer_data: PositionReviewerCreate,
    db: Session = Depends(get_db),
    current_user=Depends(admin_required),
):
    return position_service.assign_reviewer(
        db,
        position_id,
        reviewer_data.reviewer_id,
    )


@router.get(
    "/{position_id}/history",
    response_model=list[PositionStatusHistoryResponse],
)
def get_position_history(
    position_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(admin_required),
):
    position_service.get_position(db, position_id)

    return position_service.get_position_history(db, position_id)