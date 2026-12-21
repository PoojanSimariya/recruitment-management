
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.position import (
    Position,
    PositionReviewer,
    PositionSkill,
    Skill,
)
from app.models.notification import PositionStatusHistory
from app.repositories import position_repository
from app.schemas.position import PositionCreate, PositionUpdate, SkillCreate


ALLOWED_STATUSES = {
    "Draft": {"Open", "Cancelled"},
    "Open": {"Closed", "Cancelled"},
    "Closed": {"Open", "Cancelled"},
    "Cancelled": set(),
}


def create_position(
    db: Session,
    position_data: PositionCreate,
    current_user_id: int,
):
    skill_ids = [item.skill_id for item in position_data.skills]
    reviewer_ids = position_data.reviewer_ids

    if len(skill_ids) != len(set(skill_ids)):
        raise HTTPException(400, "Duplicate skills are not allowed.")

    if len(reviewer_ids) != len(set(reviewer_ids)):
        raise HTTPException(400, "Duplicate reviewers are not allowed.")

    skills = position_repository.get_skills_by_ids(db, skill_ids)

    if len(skills) != len(skill_ids):
        raise HTTPException(400, "One or more skills do not exist.")

    reviewers = position_repository.get_active_users_by_ids(
        db, reviewer_ids
    )

    if len(reviewers) != len(reviewer_ids):
        raise HTTPException(400, "One or more reviewers are invalid or inactive.")

    position = Position(
        title=position_data.title.strip(),
        description=position_data.description.strip(),
        department=position_data.department,
        location=position_data.location,
        employment_type=position_data.employment_type,
        openings=position_data.openings,
        status="Draft",
        created_by=current_user_id,
    )

    for skill_data in position_data.skills:
        skill = next(
            item for item in skills if item.id == skill_data.skill_id
        )
        position.position_skills.append(
            PositionSkill(
                skill=skill,
                required_level=skill_data.required_level,
                is_mandatory=skill_data.is_mandatory,
            )
        )

    for reviewer in reviewers:
        position.position_reviewers.append(
            PositionReviewer(reviewer=reviewer)
        )

    try:
        return position_repository.create_position(db, position)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Unable to create the position.")


def get_position(db: Session, position_id: int):
    position = position_repository.get_position_by_id(db, position_id)

    if not position:
        raise HTTPException(404, "Position not found.")

    return position


def get_positions(db: Session):
    return position_repository.get_all_positions(db)


def update_position(
    db: Session,
    position_id: int,
    position_data: PositionUpdate,
):
    position = get_position(db, position_id)

    if position.status in {"Closed", "Cancelled"}:
        raise HTTPException(
            400,
            "Closed or cancelled positions cannot be edited."
        )

    updates = position_data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        if isinstance(value, str):
            value = value.strip()
        setattr(position, field, value)

    try:
        db.commit()
        return get_position(db, position_id)
    except IntegrityError:
        db.rollback()
        raise HTTPException(400, "Unable to update the position.")


def change_position_status(
    db: Session,
    position_id: int,
    new_status: str,
    changed_by: int,
):
    position = get_position(db, position_id)

    new_status = new_status.strip().title()

    if new_status not in ALLOWED_STATUSES:
        raise HTTPException(400, "Invalid position status.")

    if new_status not in ALLOWED_STATUSES[position.status]:
        raise HTTPException(
            400,
            f"Cannot change position status from {position.status} to {new_status}."
        )

    old_status = position.status

    position.status = new_status

    history = PositionStatusHistory(
        position_id=position.id,
        old_status=old_status,
        new_status=new_status,
        changed_by=changed_by,
    )

    db.add(history)

    try:
        db.commit()
        return get_position(db, position_id)
    except IntegrityError:
        db.rollback()
        raise HTTPException(400, "Unable to update position status.")


def create_skill(db: Session, skill_data: SkillCreate):
    name = skill_data.name.strip()

    if position_repository.get_skill_by_name(db, name):
        raise HTTPException(409, "This skill already exists.")

    skill = Skill(
        name=name,
        description=skill_data.description,
    )

    db.add(skill)

    try:
        db.commit()
        db.refresh(skill)
        return skill
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "This skill already exists.")


def assign_skill(
    db: Session,
    position_id: int,
    skill_id: int,
    required_level: str | None,
    is_mandatory: bool,
):
    position = get_position(db, position_id)

    if position.status in {"Closed", "Cancelled"}:
        raise HTTPException(400, "Cannot modify a closed or cancelled position.")

    skills = position_repository.get_skills_by_ids(db, [skill_id])

    if not skills:
        raise HTTPException(404, "Skill not found.")

    if any(item.skill_id == skill_id for item in position.position_skills):
        raise HTTPException(409, "This skill is already assigned.")

    position.position_skills.append(
        PositionSkill(
            skill=skills[0],
            required_level=required_level,
            is_mandatory=is_mandatory,
        )
    )

    db.commit()
    return get_position(db, position_id)


def assign_reviewer(
    db: Session,
    position_id: int,
    reviewer_id: int,
):
    position = get_position(db, position_id)

    if position.status in {"Closed", "Cancelled"}:
        raise HTTPException(400, "Cannot modify a closed or cancelled position.")

    if any(
        item.reviewer_id == reviewer_id
        for item in position.position_reviewers
    ):
        raise HTTPException(409, "Reviewer is already assigned.")

    reviewers = position_repository.get_active_users_by_ids(
        db, [reviewer_id]
    )

    if not reviewers:
        raise HTTPException(404, "Active reviewer not found.")

    position.position_reviewers.append(
        PositionReviewer(reviewer=reviewers[0])
    )

    db.commit()
    return get_position(db, position_id)

def get_position_history(db: Session, position_id: int):
    get_position(db, position_id)

    return position_repository.get_position_status_history(
        db,
        position_id,
    )