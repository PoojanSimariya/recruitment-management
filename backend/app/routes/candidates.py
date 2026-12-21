
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, require_role
from app.database.connection import get_db
from app.models.candidate import CandidateCV
from app.schemas.candidate import (
    CandidateCreate,
    CandidateUpdate,
    CandidateSkillCreate,
    CandidateResponse,
)
from app.services import candidate_service

router = APIRouter(prefix="/candidates", tags=["Candidate Management"])

candidate_access = require_role("admin")
UPLOAD_DIR = Path("uploads/cvs")
MAX_FILE_SIZE = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx"}


@router.post("/", response_model=CandidateResponse, status_code=201)
def create_candidate(
    data: CandidateCreate,
    db: Session = Depends(get_db),
    current_user=Depends(candidate_access)
):
    return candidate_service.create_candidate(db, data)


@router.get("/", response_model=list[CandidateResponse])
def get_candidates(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return candidate_service.get_candidates(db)


@router.get("/{candidate_id}", response_model=CandidateResponse)
def get_candidate(
    candidate_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return candidate_service.get_candidate(db, candidate_id)


@router.patch("/{candidate_id}", response_model=CandidateResponse)
def update_candidate(
    candidate_id: int,
    data: CandidateUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(candidate_access)
):
    return candidate_service.update_candidate(db, candidate_id, data)


@router.post("/{candidate_id}/skills", response_model=CandidateResponse)
def add_candidate_skill(
    candidate_id: int,
    data: CandidateSkillCreate,
    db: Session = Depends(get_db),
    current_user=Depends(candidate_access)
):
    return candidate_service.add_candidate_skill(
        db, candidate_id, data
    )


@router.post("/{candidate_id}/cvs", status_code=201)
def upload_candidate_cv(
    candidate_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(candidate_access)
):
    candidate = candidate_service.get_candidate(db, candidate_id)

    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOC and DOCX files are allowed."
        )

    content = file.file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File size must not exceed 5 MB."
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    stored_name = f"{uuid4().hex}{extension}"
    file_path = UPLOAD_DIR / stored_name

    try:
        file_path.write_bytes(content)

        cv = CandidateCV(
            candidate_id=candidate.id,
            file_name=Path(file.filename).name,
            file_path=str(file_path),
            file_type=extension.lstrip("."),
            is_active=True
        )

        db.add(cv)
        db.commit()
        db.refresh(cv)

        return {
            "message": "CV uploaded successfully.",
            "cv_id": cv.id,
            "file_name": cv.file_name
        }

    except Exception:
        db.rollback()
        file_path.unlink(missing_ok=True)
        raise
    finally:
        file.file.close()
