
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.position import (
    Position,
    PositionReviewer,
    PositionSkill,
    Skill,
)
from app.models.user import User
from app.models.notification import PositionStatusHistory


def get_position_query():
    return select(Position).options(
        selectinload(Position.position_skills).selectinload(
            PositionSkill.skill
        ),
        selectinload(Position.position_reviewers).selectinload(
            PositionReviewer.reviewer
        ),
    )


def get_position_by_id(db: Session, position_id: int):
    statement = get_position_query().where(
        Position.id == position_id
    )
    return db.scalar(statement)


def get_all_positions(db: Session):
    statement = get_position_query().order_by(
        Position.created_at.desc()
    )
    return list(db.scalars(statement).all())


def create_position(db: Session, position: Position):
    db.add(position)
    db.commit()
    return get_position_by_id(db, position.id)


def get_skills_by_ids(db: Session, skill_ids: list[int]):
    statement = select(Skill).where(Skill.id.in_(skill_ids))
    return list(db.scalars(statement).all())


def get_skill_by_name(db: Session, name: str):
    return db.scalar(
        select(Skill).where(Skill.name.ilike(name))
    )


def get_active_users_by_ids(db: Session, user_ids: list[int]):
    statement = select(User).where(
        User.id.in_(user_ids),
        User.is_active.is_(True),
    )
    return list(db.scalars(statement).all())


def get_position_status_history(db: Session, position_id: int):
    statement = (
        select(PositionStatusHistory)
        .where(PositionStatusHistory.position_id == position_id)
        .order_by(PositionStatusHistory.changed_at.desc())
    )
    return list(db.scalars(statement).all())
