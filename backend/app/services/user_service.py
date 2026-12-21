
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.repositories import user_repository
from app.schemas.user import UserCreate


def register_user(db: Session, user_data: UserCreate):
    existing_user = user_repository.get_user_by_email(
        db,
        user_data.email
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists."
        )

    role_names = list(dict.fromkeys(
        role.strip().lower() for role in user_data.roles
    ))

    if not role_names or any(not role for role in role_names):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one valid role is required."
        )

    roles = user_repository.get_roles_by_names(db, role_names)

    if len(roles) != len(role_names):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="One or more specified roles do not exist."
        )

    try:
        return user_repository.create_user(
            db=db,
            full_name=user_data.full_name.strip(),
            email=str(user_data.email).lower(),
            password_hash=hash_password(user_data.password),
            roles=roles,
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Unable to create user. The email may already exist."
        )


def authenticate_user(db: Session, email: str, password: str):
    user = user_repository.get_user_by_email(
        db,
        email.lower()
    )

    if not user or not verify_password(password, user.password_hash):
        return None

    if not user.is_active:
        return None

    return user
