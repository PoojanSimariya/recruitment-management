from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class PositionRound(Base):
    __tablename__ = "position_rounds"

    __table_args__ = (
        UniqueConstraint(
            "position_id",
            "round_order",
            name="uq_position_round_order"
        ),
        CheckConstraint(
            "round_order > 0",
            name="ck_position_round_order_positive"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    position_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("positions.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    round_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    round_order: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    position: Mapped["Position"] = relationship()


class ApplicationRound(Base):
    __tablename__ = "application_rounds"

    __table_args__ = (
        CheckConstraint(
            "round_order > 0",
            name="ck_application_round_order_positive"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    application_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("applications.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    source_round_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("position_rounds.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    round_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    round_order: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="Pending",
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    application: Mapped["Application"] = relationship()
    source_round: Mapped["PositionRound | None"] = relationship()


class Interview(Base):
    __tablename__ = "interviews"

    __table_args__ = (
        CheckConstraint(
            "duration_minutes > 0",
            name="ck_interview_duration_positive"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    application_round_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("application_rounds.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    scheduled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    duration_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    meeting_link: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    interview_mode: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="Scheduled",
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    application_round: Mapped["ApplicationRound"] = relationship()

    panel_members: Mapped[list["InterviewPanel"]] = relationship(
        back_populates="interview",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

    feedback_entries: Mapped[list["InterviewFeedback"]] = relationship(
        back_populates="interview",
        cascade="all, delete-orphan",
        passive_deletes=True
    )


class InterviewPanel(Base):
    __tablename__ = "interview_panel"

    __table_args__ = (
        UniqueConstraint(
            "interview_id",
            "interviewer_id",
            name="uq_interview_panel_member"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    interview_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("interviews.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    interviewer_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    interview: Mapped["Interview"] = relationship(
        back_populates="panel_members"
    )

    interviewer: Mapped["User"] = relationship()


class InterviewFeedback(Base):
    __tablename__ = "interview_feedback"

    __table_args__ = (
        ForeignKeyConstraint(
            ["interview_id", "interviewer_id"],
            [
                "interview_panel.interview_id",
                "interview_panel.interviewer_id"
            ],
            name="fk_feedback_assigned_panel_member",
            ondelete="CASCADE"
        ),
        CheckConstraint(
            "overall_rating IS NULL OR "
            "(overall_rating >= 0 AND overall_rating <= 5)",
            name="ck_interview_feedback_rating_range"
        ),
        UniqueConstraint(
            "interview_id",
            "interviewer_id",
            name="uq_interview_feedback_member"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    interview_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("interviews.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    interviewer_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    overall_rating: Mapped[Decimal | None] = mapped_column(
        Numeric(3, 1),
        nullable=True
    )

    recommendation: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    comments: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    interview: Mapped["Interview"] = relationship(
        back_populates="feedback_entries",
        foreign_keys=[interview_id]
    )

    interviewer: Mapped["User"] = relationship(
        foreign_keys=[interviewer_id]
    )

    ratings: Mapped[list["FeedbackRating"]] = relationship(
        back_populates="feedback",
        cascade="all, delete-orphan",
        passive_deletes=True
    )


class FeedbackRating(Base):
    __tablename__ = "feedback_ratings"

    __table_args__ = (
        UniqueConstraint(
            "feedback_id",
            "skill_id",
            name="uq_feedback_skill_rating"
        ),
        CheckConstraint(
            "rating >= 0 AND rating <= 5",
            name="ck_feedback_skill_rating_range"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    feedback_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("interview_feedback.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    skill_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("skills.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    rating: Mapped[Decimal] = mapped_column(
        Numeric(3, 1),
        nullable=False
    )

    remarks: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    feedback: Mapped["InterviewFeedback"] = relationship(
        back_populates="ratings"
    )

    skill: Mapped["Skill"] = relationship()