
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, require_role
from app.database.connection import get_db
from app.schemas.interview import (
    ApplicationRoundResponse,
    InterviewCreate,
    InterviewFeedbackCreate,
    InterviewFeedbackResponse,
    InterviewPanelCreate,
    InterviewResponse,
    InterviewStatusUpdate,
    PositionRoundCreate,
    PositionRoundResponse,
)
from app.services import interview_service


router = APIRouter(
    prefix="/interviews",
    tags=["Interview Management"]
)


@router.post(
    "/positions/{position_id}/rounds",
    response_model=PositionRoundResponse,
    status_code=201
)
def create_position_round(
    position_id: int,
    data: PositionRoundCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("admin")),
):
    return interview_service.create_position_round(
        db, position_id, data
    )


@router.get(
    "/positions/{position_id}/rounds",
    response_model=list[PositionRoundResponse]
)
def get_position_rounds(
    position_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return interview_service.get_position_rounds(db, position_id)


@router.post(
    "/applications/{application_id}/initialize-rounds",
    response_model=list[ApplicationRoundResponse]
)
def initialize_application_rounds(
    application_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("admin")),
):
    return interview_service.initialize_application_rounds(
        db, application_id
    )


@router.get(
    "/applications/{application_id}/rounds",
    response_model=list[ApplicationRoundResponse]
)
def get_application_rounds(
    application_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return interview_service.get_application_rounds(
        db, application_id
    )


@router.patch(
    "/rounds/{round_id}/status",
    response_model=ApplicationRoundResponse
)
def update_application_round_status(
    round_id: int,
    data: InterviewStatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("admin")),
):
    return interview_service.update_application_round_status(
        db, round_id, data.status
    )


@router.post(
    "/",
    response_model=InterviewResponse,
    status_code=201
)
def schedule_interview(
    data: InterviewCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("admin")),
):
    return interview_service.schedule_interview(db, data)


@router.get(
    "/",
    response_model=list[InterviewResponse]
)
def get_all_interviews(
    db: Session = Depends(get_db),
    current_user=Depends(require_role("admin")),
):
    return interview_service.get_all_interviews(db)


@router.get(
    "/{interview_id}",
    response_model=InterviewResponse
)
def get_interview(
    interview_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return interview_service.get_interview(db, interview_id)


@router.patch(
    "/{interview_id}/status",
    response_model=InterviewResponse
)
def update_interview_status(
    interview_id: int,
    data: InterviewStatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("admin")),
):
    return interview_service.update_interview_status(
        db, interview_id, data.status
    )


@router.post(
    "/{interview_id}/panel",
    response_model=InterviewResponse
)
def assign_interview_panel(
    interview_id: int,
    data: InterviewPanelCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("admin")),
):
    return interview_service.assign_interview_panel(
        db, interview_id, data.interviewer_ids
    )


@router.post(
    "/{interview_id}/feedback",
    response_model=InterviewFeedbackResponse,
    status_code=201
)
def submit_interview_feedback(
    interview_id: int,
    data: InterviewFeedbackCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return interview_service.submit_interview_feedback(
        db, interview_id, current_user.id, data
    )


@router.get(
    "/{interview_id}/feedback",
    response_model=list[InterviewFeedbackResponse]
)
def get_interview_feedback(
    interview_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("admin")),
):
    return interview_service.get_interview_feedback(
        db, interview_id
    )


@router.get(
    "/my-feedback",
    response_model=list[InterviewFeedbackResponse]
)
def get_my_interview_feedback(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return interview_service.get_my_interview_feedback(
        db, current_user.id
    )
