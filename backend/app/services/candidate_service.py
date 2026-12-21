
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.candidate import Candidate, CandidateSkill
from app.repositories import candidate_repository


def create_candidate(db: Session, data):
    email = str(data.email).lower()

    if candidate_repository.get_candidate_by_email(db, email):
        raise HTTPException(
            status_code=409,
            detail="A candidate with this email already exists."
        )

    candidate = Candidate(
        first_name=data.first_name.strip(),
        last_name=data.last_name.strip() if data.last_name else None,
        email=email,
        phone=data.phone,
        address=data.address
    )

    try:
        return candidate_repository.create_candidate(db, candidate)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Candidate could not be created."
        )


def get_candidate(db: Session, candidate_id: int):
    candidate = candidate_repository.get_candidate_by_id(
        db, candidate_id
    )

    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found.")

    return candidate


def get_candidates(db: Session):
    return candidate_repository.get_all_candidates(db)


def update_candidate(db: Session, candidate_id: int, data):
    candidate = get_candidate(db, candidate_id)
    updates = data.model_dump(exclude_unset=True)

    if "email" in updates and updates["email"] is not None:
        updates["email"] = str(updates["email"]).lower()
        existing = candidate_repository.get_candidate_by_email(
            db, updates["email"]
        )
        if existing and existing.id != candidate_id:
            raise HTTPException(
                status_code=409,
                detail="Email is already used by another candidate."
            )

    for field, value in updates.items():
        if isinstance(value, str):
            value = value.strip()
        setattr(candidate, field, value)

    try:
        db.commit()
        return candidate_repository.get_candidate_by_id(db, candidate_id)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Update conflict.")


def add_candidate_skill(db: Session, candidate_id: int, data):
    candidate = get_candidate(db, candidate_id)

    skill = candidate_repository.get_skill_by_id(db, data.skill_id)
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found.")

    existing = candidate_repository.get_candidate_skill(
        db, candidate_id, data.skill_id
    )
    if existing:
        raise HTTPException(
            status_code=409,
            detail="This skill is already assigned to the candidate."
        )

    candidate_skill = CandidateSkill(
        candidate_id=candidate.id,
        skill_id=data.skill_id,
        experience_years=data.experience_years,
        proficiency_level=data.proficiency_level
    )

    try:
        db.add(candidate_skill)
        db.commit()
        return candidate_repository.get_candidate_by_id(db, candidate_id)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Could not assign skill to candidate."
        )
