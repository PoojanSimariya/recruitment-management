
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.application import Application
from app.models.candidate import CandidateCV
from app.models.notification import ApplicationStatusHistory
from app.models.position import Position


def get_application_query():
    return select(Application).options(
        selectinload(Application.candidate),
        selectinload(Application.position),
        selectinload(Application.cv)
    )


def get_application_by_id(db: Session, application_id: int):
    statement = get_application_query().where(
        Application.id == application_id
    )
    return db.scalar(statement)


def get_all_applications(db: Session):
    statement = get_application_query().order_by(
        Application.applied_at.desc()
    )
    return list(db.scalars(statement).all())


def get_applications_by_candidate(db: Session, candidate_id: int):
    statement = get_application_query().where(
        Application.candidate_id == candidate_id
    )
    return list(db.scalars(statement).all())


def get_candidate_cv(db: Session, cv_id: int):
    return db.get(CandidateCV, cv_id)


def get_position(db: Session, position_id: int):
    return db.get(Position, position_id)


def get_application_status_history(db: Session, application_id: int):
    statement = (
        select(ApplicationStatusHistory)
        .where(
            ApplicationStatusHistory.application_id == application_id
        )
        .order_by(ApplicationStatusHistory.changed_at.desc())
    )
    return list(db.scalars(statement).all())
