
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.user import Role, User, UserRole


def get_user_by_email(db: Session, email: str) -> User | None:
    statement = (
        select(User)
        .options(
            selectinload(User.user_roles).selectinload(UserRole.role)
        )
        .where(User.email == email)
    )

    return db.scalar(statement)


def get_user_by_id(db: Session, user_id: int) -> User | None:
    statement = (
        select(User)
        .options(
            selectinload(User.user_roles).selectinload(UserRole.role)
        )
        .where(User.id == user_id)
    )

    return db.scalar(statement)


def get_roles_by_names(db: Session, role_names: list[str]) -> list[Role]:
    statement = select(Role).where(Role.name.in_(role_names))
    return list(db.scalars(statement).all())


def create_user(
    db: Session,
    full_name: str,
    email: str,
    password_hash: str,
    roles: list[Role],
) -> User:
    user = User(
        full_name=full_name,
        email=email,
        password_hash=password_hash,
        is_active=True,
    )

    db.add(user)

    for role in roles:
        user.user_roles.append(UserRole(role=role))

    db.commit()

    return get_user_by_id(db, user.id)
