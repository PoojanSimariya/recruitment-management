
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.notification import ApplicationStatusHistory
from app.repositories import application_repository
from app.models.notification import Notification
from app.models.position import Position


ALLOWED_STATUSES = {
    "Applied",
    "Screening",
    "Shortlisted",
    "Interview",
    "Selected",
    "Rejected",
    "Withdrawn"
}


def create_application(db: Session, data, current_user_id: int):
    position = application_repository.get_position(
        db, data.position_id
    )

    if not position:
        raise HTTPException(status_code=404, detail="Position not found.")

    if position.status != "Open":
        raise HTTPException(
            status_code=400,
            detail="Applications can only be submitted for open positions."
        )

    if data.cv_id is not None:
        cv = application_repository.get_candidate_cv(db, data.cv_id)

        if not cv or cv.candidate_id != data.candidate_id or not cv.is_active:
            raise HTTPException(
                status_code=400,
                detail="Selected CV does not belong to this candidate or is inactive."
            )

    application = Application(
        candidate_id=data.candidate_id,
        position_id=data.position_id,
        cv_id=data.cv_id,
        current_status="Applied"
    )

    try:
        db.add(application)
        db.flush()

        history = ApplicationStatusHistory(
            application_id=application.id,
            old_status=None,
            new_status="Applied",
            changed_by=current_user_id
        )

        db.add(history)
        db.commit()

        return application_repository.get_application_by_id(
            db, application.id
        )

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Application already exists or contains invalid references."
        )


def get_application(db: Session, application_id: int):
    application = application_repository.get_application_by_id(
        db, application_id
    )

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found."
        )

    return application


def get_applications(db: Session):
    return application_repository.get_all_applications(db)


def get_candidate_applications(db: Session, candidate_id: int):
    return application_repository.get_applications_by_candidate(
        db, candidate_id
    )


def update_application_status(
    db: Session,
    application_id: int,
    new_status: str,
    current_user_id: int
):
    application = get_application(db, application_id)
    new_status = new_status.strip().title()

    if new_status not in ALLOWED_STATUSES:
        raise HTTPException(
            status_code=400,
            detail="Invalid application status."
        )

    old_status = application.current_status

    if old_status == new_status:
        raise HTTPException(
            status_code=400,
            detail="Application already has this status."
        )

    if old_status in {"Rejected", "Withdrawn", "Selected"}:
        raise HTTPException(
            status_code=400,
            detail="Cannot change a finalized application."
        )

    application.current_status = new_status

    history = ApplicationStatusHistory(
        application_id=application.id,
        old_status=old_status,
        new_status=new_status,
        changed_by=current_user_id
    )

    try:
        db.add(history)
        position = db.get(Position, application.position_id)

        if position:
            db.add(
                Notification(
                    user_id=position.created_by,
                    title="Application Status Updated",
                    message=(
                        f"Application #{application.id} status changed "
                        f"from {old_status} to {new_status}."
                    ),
                    notification_type="Application"
                )
            )
        db.commit()

        return application_repository.get_application_by_id(
            db, application_id
        )

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not update application status."
        )


def get_application_history(db: Session, application_id: int):
    get_application(db, application_id)

    return application_repository.get_application_status_history(
        db, application_id
    )
