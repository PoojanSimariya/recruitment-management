
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.candidate import Candidate
from app.models.candidate import CandidateSkill
from app.models.candidate import CandidateCV
from app.models.position import Skill


def get_candidate_query():
    return select(Candidate).options(
        selectinload(Candidate.cvs),
        selectinload(Candidate.candidate_skills).selectinload(
            CandidateSkill.skill
        )
    )


def get_candidate_by_id(db: Session, candidate_id: int):
    statement = get_candidate_query().where(
        Candidate.id == candidate_id
    )
    return db.scalar(statement)


def get_candidate_by_email(db: Session, email: str):
    return db.scalar(
        select(Candidate).where(Candidate.email == email)
    )


def get_all_candidates(db: Session):
    statement = get_candidate_query().order_by(
        Candidate.created_at.desc()
    )
    return list(db.scalars(statement).all())


def create_candidate(db: Session, candidate: Candidate):
    db.add(candidate)
    db.commit()
    return get_candidate_by_id(db, candidate.id)


def get_skill_by_id(db: Session, skill_id: int):
    return db.get(Skill, skill_id)


def get_candidate_skill(
    db: Session,
    candidate_id: int,
    skill_id: int
):
    return db.scalar(
        select(CandidateSkill).where(
            CandidateSkill.candidate_id == candidate_id,
            CandidateSkill.skill_id == skill_id
        )
    )


def get_candidate_cvs(db: Session, candidate_id: int):
    return list(
        db.scalars(
            select(CandidateCV).where(
                CandidateCV.candidate_id == candidate_id
            ).order_by(CandidateCV.uploaded_at.desc())
        ).all()
    )
