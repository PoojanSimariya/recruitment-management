
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, require_role
from app.database.connection import get_db
from app.schemas.application import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationStatusUpdate,
    ApplicationStatusHistoryResponse,
)
from app.services import application_service


router = APIRouter(
    prefix="/applications",
    tags=["Application Management"]
)

admin_required = require_role("admin")


@router.post("/", response_model=ApplicationResponse, status_code=201)
def create_application(
    data: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user=Depends(admin_required)
):
    return application_service.create_application(
        db, data, current_user.id
    )


@router.get("/", response_model=list[ApplicationResponse])
def get_applications(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return application_service.get_applications(db)


@router.get("/{application_id}", response_model=ApplicationResponse)
def get_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return application_service.get_application(db, application_id)


@router.get(
    "/candidate/{candidate_id}",
    response_model=list[ApplicationResponse]
)
def get_candidate_applications(
    candidate_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return application_service.get_candidate_applications(
        db, candidate_id
    )


@router.patch(
    "/{application_id}/status",
    response_model=ApplicationResponse
)
def update_application_status(
    application_id: int,
    data: ApplicationStatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(admin_required)
):
    return application_service.update_application_status(
        db,
        application_id,
        data.status,
        current_user.id
    )


@router.get(
    "/{application_id}/history",
    response_model=list[ApplicationStatusHistoryResponse]
)
def get_application_history(
    application_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return application_service.get_application_history(
        db, application_id
    )
