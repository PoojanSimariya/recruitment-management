
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, require_role
from app.database.connection import get_db
from app.schemas.screening import (
    ScreeningReviewCreate,
    ScreeningReviewResponse,
)
from app.services import screening_service


router = APIRouter(
    prefix="/screening",
    tags=["Screening Management"]
)


@router.post(
    "/applications/{application_id}",
    response_model=ScreeningReviewResponse,
    status_code=201
)
def submit_screening_review(
    application_id: int,
    review_data: ScreeningReviewCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return screening_service.create_screening_review(
        db=db,
        application_id=application_id,
        reviewer_id=current_user.id,
        data=review_data,
    )


@router.get(
    "/my-reviews",
    response_model=list[ScreeningReviewResponse]
)
def get_my_screening_reviews(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return screening_service.get_reviewer_screening_reviews(
        db, current_user.id
    )


@router.get(
    "/",
    response_model=list[ScreeningReviewResponse]
)
def get_all_screening_reviews(
    db: Session = Depends(get_db),
    current_user=Depends(require_role("admin")),
):
    return screening_service.get_all_screening_reviews(db)


@router.get(
    "/applications/{application_id}",
    response_model=list[ScreeningReviewResponse]
)
def get_application_screening_reviews(
    application_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("admin")),
):
    return screening_service.get_application_screening_reviews(
        db, application_id
    )


@router.get(
    "/{review_id}",
    response_model=ScreeningReviewResponse
)
def get_screening_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    review = screening_service.get_screening_review(db, review_id)

    is_admin = any(
        user_role.role.name == "admin"
        for user_role in current_user.user_roles
    )

    if not is_admin and review.reviewer_id != current_user.id:
        from fastapi import HTTPException, status

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot access another reviewer's screening record."
        )

    return review
