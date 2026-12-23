
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.application import Application
from app.models.candidate import Candidate
from app.models.interview import (
    ApplicationRound,
    FeedbackRating,
    Interview,
    InterviewFeedback,
    InterviewPanel,
    PositionRound,
)
from app.models.position import Position, Skill
from app.models.user import User


def get_position(db: Session, position_id: int):
    return db.get(Position, position_id)


def get_application(db: Session, application_id: int):
    statement = (
        select(Application)
        .options(selectinload(Application.position))
        .where(Application.id == application_id)
    )
    return db.scalar(statement)


def get_position_rounds(db: Session, position_id: int):
    statement = (
        select(PositionRound)
        .where(PositionRound.position_id == position_id)
        .order_by(PositionRound.round_order)
    )
    return list(db.scalars(statement).all())


def get_application_rounds(db: Session, application_id: int):
    statement = (
        select(ApplicationRound)
        .where(ApplicationRound.application_id == application_id)
        .order_by(ApplicationRound.round_order)
    )
    return list(db.scalars(statement).all())


def get_application_round(db: Session, round_id: int):
    return db.get(ApplicationRound, round_id)


def get_interview(db: Session, interview_id: int):
    statement = (
        select(Interview)
        .options(
            selectinload(Interview.panel_members),
            selectinload(Interview.feedback_entries).selectinload(
                InterviewFeedback.ratings
            ),
        )
        .where(Interview.id == interview_id)
    )
    return db.scalar(statement)


def get_all_interviews(db: Session):
    statement = (
        select(Interview)
        .options(selectinload(Interview.panel_members))
        .order_by(Interview.scheduled_at.desc())
    )
    return list(db.scalars(statement).all())


def get_user(db: Session, user_id: int):
    return db.get(User, user_id)


def get_panel_member(
    db: Session,
    interview_id: int,
    interviewer_id: int
):
    statement = select(InterviewPanel).where(
        InterviewPanel.interview_id == interview_id,
        InterviewPanel.interviewer_id == interviewer_id,
    )
    return db.scalar(statement)


def get_feedback(db: Session, interview_id: int, interviewer_id: int):
    statement = (
        select(InterviewFeedback)
        .options(selectinload(InterviewFeedback.ratings))
        .where(
            InterviewFeedback.interview_id == interview_id,
            InterviewFeedback.interviewer_id == interviewer_id,
        )
    )
    return db.scalar(statement)


def get_interview_feedback(db: Session, interview_id: int):
    statement = (
        select(InterviewFeedback)
        .options(selectinload(InterviewFeedback.ratings))
        .where(InterviewFeedback.interview_id == interview_id)
    )
    return list(db.scalars(statement).all())


def get_skill(db: Session, skill_id: int):
    return db.get(Skill, skill_id)
