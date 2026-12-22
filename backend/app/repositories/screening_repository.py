
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.application import Application
from app.models.notification import ApplicationStatusHistory
from app.models.position import Position
from app.models.screening import ScreeningReview


def get_application_for_screening(db: Session, application_id: int):
    statement = (
        select(Application)
        .options(
            selectinload(Application.position).selectinload(
                Position.position_skills
            ),
            selectinload(Application.position).selectinload(
                Position.position_reviewers
            ),
        )
        .where(Application.id == application_id)
    )

    return db.scalar(statement)


def get_screening_review(
    db: Session,
    review_id: int
):
    statement = (
        select(ScreeningReview)
        .options(
            selectinload(ScreeningReview.skill_assessments),
            selectinload(ScreeningReview.reviewer),
        )
        .where(ScreeningReview.id == review_id)
    )

    return db.scalar(statement)


def get_review_by_application_and_reviewer(
    db: Session,
    application_id: int,
    reviewer_id: int
):
    statement = select(ScreeningReview).where(
        ScreeningReview.application_id == application_id,
        ScreeningReview.reviewer_id == reviewer_id,
    )

    return db.scalar(statement)


def get_all_screening_reviews(db: Session):
    statement = (
        select(ScreeningReview)
        .options(
            selectinload(ScreeningReview.skill_assessments),
            selectinload(ScreeningReview.reviewer),
        )
        .order_by(ScreeningReview.reviewed_at.desc())
    )

    return list(db.scalars(statement).all())


def get_application_screening_reviews(
    db: Session,
    application_id: int
):
    statement = (
        select(ScreeningReview)
        .options(
            selectinload(ScreeningReview.skill_assessments),
            selectinload(ScreeningReview.reviewer),
        )
        .where(ScreeningReview.application_id == application_id)
        .order_by(ScreeningReview.reviewed_at.desc())
    )

    return list(db.scalars(statement).all())


def get_reviewer_screening_reviews(
    db: Session,
    reviewer_id: int
):
    statement = (
        select(ScreeningReview)
        .options(selectinload(ScreeningReview.skill_assessments))
        .where(ScreeningReview.reviewer_id == reviewer_id)
        .order_by(ScreeningReview.reviewed_at.desc())
    )

    return list(db.scalars(statement).all())


def get_skill_ids_for_position(position):
    return {
        position_skill.skill_id
        for position_skill in position.position_skills
    }
