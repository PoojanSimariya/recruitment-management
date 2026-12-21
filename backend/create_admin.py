
from getpass import getpass

from sqlalchemy import select

from app.core.security import hash_password
from app.database.connection import SessionLocal
from app.models.user import Role, User, UserRole
import app.models


def create_initial_admin():
    full_name = input("Admin full name: ").strip()
    email = input("Admin email: ").strip().lower()
    password = getpass("Admin password: ")

    if len(full_name) < 2:
        print("Please enter a valid name.")
        return

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    db = SessionLocal()

    try:
        existing_user = db.scalar(
            select(User).where(User.email == email)
        )

        if existing_user:
            print("A user with this email already exists.")
            return

        admin_role = db.scalar(
            select(Role).where(Role.name == "admin")
        )

        if admin_role is None:
            admin_role = Role(
                name="admin",
                description="System administrator"
            )
            db.add(admin_role)

        recruiter_role = db.scalar(
            select(Role).where(Role.name == "recruiter")
        )

        if recruiter_role is None:
            db.add(
                Role(
                    name="recruiter",
                    description="Recruitment team member"
                )
            )

        user = User(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            is_active=True,
        )

        user.user_roles.append(UserRole(role=admin_role))

        db.add(user)
        db.commit()

        print("Initial admin account created successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    create_initial_admin()
