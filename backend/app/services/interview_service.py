
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload
from app.models.position import PositionSkill
from app.models.notification import Notification
from app.models.application import Application
from app.models.position import Position

from app.models.interview import (
    ApplicationRound,
    FeedbackRating,
    Interview,
    InterviewFeedback,
    InterviewPanel,
    PositionRound,
)
from app.models.position import Position
from app.repositories import interview_repository as repository


INTERVIEW_STATUSES = {
    "Scheduled", "In Progress", "Completed", "Cancelled"
}

ROUND_STATUSES = {
    "Pending", "In Progress", "Completed", "Rejected"
}


def create_position_round(db, position_id, data):
    position = repository.get_position(db, position_id)

    if not position:
        raise HTTPException(404, "Position not found.")

    round_item = PositionRound(
        position_id=position_id,
        round_name=data.round_name,
        round_order=data.round_order,
        description=data.description,
    )

    try:
        db.add(round_item)
        db.commit()
        db.refresh(round_item)
        return round_item
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409, "A round with this order already exists for this position."
        )


def get_position_rounds(db, position_id):
    if not repository.get_position(db, position_id):
        raise HTTPException(404, "Position not found.")

    return repository.get_position_rounds(db, position_id)


def initialize_application_rounds(db, application_id):
    application = repository.get_application(db, application_id)

    if not application:
        raise HTTPException(404, "Application not found.")

    if application.current_status not in {
        "Shortlisted", "Interview"
    }:
        raise HTTPException(
            400,
            "Interview rounds can only be initialized for shortlisted applications."
        )

    existing_rounds = repository.get_application_rounds(
        db, application_id
    )

    if existing_rounds:
        raise HTTPException(
            409, "Interview rounds have already been initialized."
        )

    position_rounds = repository.get_position_rounds(
        db, application.position_id
    )

    active_rounds = [
        round_item for round_item in position_rounds
        if round_item.is_active
    ]

    if not active_rounds:
        raise HTTPException(
            400, "No active interview rounds are configured for this position."
        )

    try:
        application_rounds = [
            ApplicationRound(
                application_id=application_id,
                source_round_id=round_item.id,
                round_name=round_item.round_name,
                round_order=round_item.round_order,
                status="Pending",
            )
            for round_item in active_rounds
        ]

        db.add_all(application_rounds)
        db.commit()

        return repository.get_application_rounds(db, application_id)

    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Could not initialize interview rounds.")


def get_application_rounds(db, application_id):
    if not repository.get_application(db, application_id):
        raise HTTPException(404, "Application not found.")

    return repository.get_application_rounds(db, application_id)


def update_application_round_status(db, round_id, new_status):
    if new_status not in ROUND_STATUSES:
        raise HTTPException(400, "Invalid interview round status.")

    round_item = repository.get_application_round(db, round_id)

    if not round_item:
        raise HTTPException(404, "Application round not found.")

    round_item.status = new_status
    db.commit()
    db.refresh(round_item)

    return round_item


def schedule_interview(db, data):
    application_round = repository.get_application_round(
        db, data.application_round_id
    )

    if not application_round:
        raise HTTPException(404, "Application round not found.")

    if application_round.status in {"Completed", "Rejected"}:
        raise HTTPException(
            400, "Cannot schedule an interview for a closed round."
        )

    if data.scheduled_at.tzinfo is None:
        raise HTTPException(
            400, "Scheduled date and time must include a timezone."
        )

    if data.interview_mode not in {"Online", "Offline", "Hybrid"}:
        raise HTTPException(
            400, "Interview mode must be Online, Offline, or Hybrid."
        )

    interview = Interview(
        application_round_id=data.application_round_id,
        scheduled_at=data.scheduled_at,
        duration_minutes=data.duration_minutes,
        meeting_link=data.meeting_link,
        interview_mode=data.interview_mode,
    )

    db.add(interview)
    db.flush()

    application = db.get(
        Application,
        application_round.application_id
    )

    position = db.get(Position, application.position_id)

    if position:
        db.add(
            Notification(
                user_id=position.created_by,
                title="Interview Scheduled",
                message=(
                    f"An interview has been scheduled for "
                    f"application #{application.id}."
                ),
                notification_type="Interview"
            )
        )

    db.commit()
    db.refresh(interview)

    return interview


def get_interview(db, interview_id):
    interview = repository.get_interview(db, interview_id)

    if not interview:
        raise HTTPException(404, "Interview not found.")

    return interview


def get_all_interviews(db):
    return repository.get_all_interviews(db)


def update_interview_status(db, interview_id, new_status):
    if new_status not in INTERVIEW_STATUSES:
        raise HTTPException(400, "Invalid interview status.")

    interview = get_interview(db, interview_id)

    if interview.status in {"Completed", "Cancelled"}:
        raise HTTPException(
            400, "A completed or cancelled interview cannot be changed."
        )

    interview.status = new_status
    db.commit()
    db.refresh(interview)

    return interview


def assign_interview_panel(db, interview_id, interviewer_ids):
    interview = get_interview(db, interview_id)

    if interview.status != "Scheduled":
        raise HTTPException(
            400, "Panel members can only be assigned to scheduled interviews."
        )

    try:
        for interviewer_id in interviewer_ids:
            user = repository.get_user(db, interviewer_id)

            if not user or not user.is_active:
                raise HTTPException(
                    404,
                    f"Active interviewer with ID {interviewer_id} not found."
                )

            existing_member = repository.get_panel_member(
                db, interview_id, interviewer_id
            )

            if existing_member:
                raise HTTPException(
                    409,
                    f"User {interviewer_id} is already assigned to this interview."
                )

            db.add(
                InterviewPanel(
                    interview_id=interview_id,
                    interviewer_id=interviewer_id,
                )
            )
            db.add(
                Notification(
                    user_id=interviewer_id,
                    title="Interview Panel Assignment",
                    message=(
                        f"You have been assigned to interview #{interview_id}."
                    ),
                    notification_type="Interview"
                )
            )

        db.commit()

    except Exception:
        db.rollback()
        raise

    return get_interview(db, interview_id)


def submit_interview_feedback(
    db,
    interview_id,
    interviewer_id,
    data
):
    interview = get_interview(db, interview_id)

    if interview.status not in {"Scheduled", "In Progress"}:
        raise HTTPException(
            400, "Feedback cannot be submitted for this interview."
        )

    panel_member = repository.get_panel_member(
        db, interview_id, interviewer_id
    )

    if not panel_member:
        raise HTTPException(
            403, "You are not assigned to this interview panel."
        )

    if repository.get_feedback(db, interview_id, interviewer_id):
        raise HTTPException(
            409, "You have already submitted feedback for this interview."
        )

    application_round = repository.get_application_round(
        db, interview.application_round_id
    )

    application = repository.get_application(
        db, application_round.application_id
    )

    statement = select(PositionSkill.skill_id).where(
    	PositionSkill.position_id == application.position_id
    )

    required_skill_ids = set(db.scalars(statement).all())

    submitted_skill_ids = {
        item.skill_id for item in data.ratings
    }

    if submitted_skill_ids - required_skill_ids:
        raise HTTPException(
            400, "One or more ratings refer to skills not required for this position."
        )

    try:
        feedback = InterviewFeedback(
            interview_id=interview_id,
            interviewer_id=interviewer_id,
            overall_rating=data.overall_rating,
            recommendation=data.recommendation,
            comments=data.comments,
        )

        db.add(feedback)
        db.flush()

        for item in data.ratings:
            db.add(
                FeedbackRating(
                    feedback_id=feedback.id,
                    skill_id=item.skill_id,
                    rating=item.rating,
                    remarks=item.remarks,
                )
            )

        db.commit()

        statement = (
            select(InterviewFeedback)
            .options(selectinload(InterviewFeedback.ratings))
            .where(InterviewFeedback.id == feedback.id)
        )

        return db.scalar(statement)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409, "Feedback already exists or submitted data is invalid."
        )


def get_interview_feedback(db, interview_id):
    get_interview(db, interview_id)
    return repository.get_interview_feedback(db, interview_id)


def get_my_interview_feedback(db, interviewer_id):
    statement = (
        select(InterviewFeedback)
        .options(selectinload(InterviewFeedback.ratings))
        .where(InterviewFeedback.interviewer_id == interviewer_id)
        .order_by(InterviewFeedback.submitted_at.desc())
    )

    return list(db.scalars(statement).all())
