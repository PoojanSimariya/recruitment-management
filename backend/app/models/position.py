
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class Position(Base):
    __tablename__ = "positions"

    __table_args__ = (
        CheckConstraint(
            "openings > 0",
            name="ck_position_openings_positive"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    department: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    location: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True
    )

    employment_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    openings: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="Draft"
    )

    created_by: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    creator: Mapped["User"] = relationship(
        foreign_keys=[created_by]
    )

    position_skills: Mapped[list["PositionSkill"]] = relationship(
        back_populates="position",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

    position_reviewers: Mapped[list["PositionReviewer"]] = relationship(
        back_populates="position",
        cascade="all, delete-orphan",
        passive_deletes=True
    )


class Skill(Base):
    __tablename__ = "skills"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    position_skills: Mapped[list["PositionSkill"]] = relationship(
        back_populates="skill",
        passive_deletes=True
    )


class PositionSkill(Base):
    __tablename__ = "position_skills"

    __table_args__ = (
        UniqueConstraint(
            "position_id",
            "skill_id",
            name="uq_position_skill"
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

    skill_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("skills.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    required_level: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    is_mandatory: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    position: Mapped["Position"] = relationship(
        back_populates="position_skills"
    )

    skill: Mapped["Skill"] = relationship(
        back_populates="position_skills"
    )


class PositionReviewer(Base):
    __tablename__ = "position_reviewers"

    __table_args__ = (
        UniqueConstraint(
            "position_id",
            "reviewer_id",
            name="uq_position_reviewer"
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

    reviewer_id: Mapped[int] = mapped_column(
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

    position: Mapped["Position"] = relationship(
        back_populates="position_reviewers"
    )

    reviewer: Mapped["User"] = relationship(
        foreign_keys=[reviewer_id]
    )
