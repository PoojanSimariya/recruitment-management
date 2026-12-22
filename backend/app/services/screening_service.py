
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.notification import ApplicationStatusHistory
from app.models.screening import (
    ScreeningReview,
    ScreeningSkillAssessment,
)
from app.repositories import screening_repository as repository


RECOMMENDATION_STATUS = {
    "Shortlisted": "Shortlisted",
    "Rejected": "Rejected",
    "Further Review": "Screening",
}


def create_screening_review(
    db: Session,
    application_id: int,
    reviewer_id: int,
    data
):
    application = repository.get_application_for_screening(
        db, application_id
    )

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found."
        )

    if application.current_status not in {"Applied", "Screening"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This application is not available for screening."
        )

    assigned_reviewer_ids = {
        item.reviewer_id
        for item in application.position.position_reviewers
    }

    if reviewer_id not in assigned_reviewer_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not assigned to review this position."
        )

    existing_review = repository.get_review_by_application_and_reviewer(
        db, application_id, reviewer_id
    )

    if existing_review:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already submitted a screening review."
        )

    required_skill_ids = repository.get_skill_ids_for_position(
        application.position
    )

    submitted_skill_ids = {
        assessment.skill_id
        for assessment in data.skill_assessments
    }

    invalid_skill_ids = submitted_skill_ids - required_skill_ids

    if invalid_skill_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="One or more assessed skills are not required for this position."
        )

    try:
        review = ScreeningReview(
            application_id=application_id,
            reviewer_id=reviewer_id,
            overall_rating=data.overall_rating,
            recommendation=data.recommendation,
            remarks=data.remarks,
        )

        db.add(review)
        db.flush()

        for assessment in data.skill_assessments:
            db.add(
                ScreeningSkillAssessment(
                    screening_review_id=review.id,
                    skill_id=assessment.skill_id,
                    experience_years=assessment.experience_years,
                    rating=assessment.rating,
                    remarks=assessment.remarks,
                )
            )

        new_status = RECOMMENDATION_STATUS[data.recommendation]
        old_status = application.current_status

        if new_status != old_status:
            application.current_status = new_status

            db.add(
                ApplicationStatusHistory(
                    application_id=application.id,
                    old_status=old_status,
                    new_status=new_status,
                    changed_by=reviewer_id,
                )
            )

        db.commit()

        return repository.get_screening_review(db, review.id)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A screening review already exists or the submitted data is invalid."
        )


def get_screening_review(db: Session, review_id: int):
    review = repository.get_screening_review(db, review_id)

    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Screening review not found."
        )

    return review


def get_all_screening_reviews(db: Session):
    return repository.get_all_screening_reviews(db)


def get_application_screening_reviews(
    db: Session,
    application_id: int
):
    application = repository.get_application_for_screening(
        db, application_id
    )

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found."
        )

    return repository.get_application_screening_reviews(
        db, application_id
    )


def get_reviewer_screening_reviews(
    db: Session,
    reviewer_id: int
):
    return repository.get_reviewer_screening_reviews(db, reviewer_id)
