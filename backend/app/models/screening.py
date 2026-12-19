from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class ScreeningReview(Base):
    __tablename__ = "screening_reviews"

    __table_args__ = (
        UniqueConstraint(
            "application_id",
            "reviewer_id",
            name="uq_application_reviewer_screening"
        ),
        CheckConstraint(
            "overall_rating >= 0 AND overall_rating <= 5",
            name="ck_screening_rating_range"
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

    reviewer_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    overall_rating: Mapped[Decimal | None] = mapped_column(
        Numeric(3, 1),
        nullable=True
    )

    recommendation: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    remarks: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    reviewed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    application: Mapped["Application"] = relationship()
    reviewer: Mapped["User"] = relationship()

    skill_assessments: Mapped[list["ScreeningSkillAssessment"]] = relationship(
        back_populates="screening_review",
        cascade="all, delete-orphan",
        passive_deletes=True
    )


class ScreeningSkillAssessment(Base):
    __tablename__ = "screening_skill_assessments"

    __table_args__ = (
        UniqueConstraint(
            "screening_review_id",
            "skill_id",
            name="uq_screening_review_skill"
        ),
        CheckConstraint(
            "experience_years IS NULL OR experience_years >= 0",
            name="ck_screening_experience_non_negative"
        ),
        CheckConstraint(
            "rating IS NULL OR (rating >= 0 AND rating <= 5)",
            name="ck_screening_skill_rating_range"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    screening_review_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("screening_reviews.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    skill_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("skills.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    experience_years: Mapped[Decimal | None] = mapped_column(
        Numeric(4, 1),
        nullable=True
    )

    rating: Mapped[Decimal | None] = mapped_column(
        Numeric(3, 1),
        nullable=True
    )

    remarks: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    screening_review: Mapped["ScreeningReview"] = relationship(
        back_populates="skill_assessments"
    )

    skill: Mapped["Skill"] = relationship()