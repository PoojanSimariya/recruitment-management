from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class Application(Base):
    __tablename__ = "applications"

    __table_args__ = (
        UniqueConstraint(
            "candidate_id",
            "position_id",
            name="uq_candidate_position_application"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    candidate_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("candidates.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    position_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("positions.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    cv_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("candidate_cvs.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    applied_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    current_status: Mapped[str] = mapped_column(
        String(30),
        default="Applied",
        nullable=False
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

    candidate: Mapped["Candidate"] = relationship()
    position: Mapped["Position"] = relationship()
    cv: Mapped["CandidateCV | None"] = relationship()