from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.repositories import notification_repository as repository


def create_notification(db: Session, data):
    return repository.create_notification(
        db,
        data.model_dump()
    )


def get_my_notifications(db: Session, user_id: int):
    return repository.get_user_notifications(db, user_id)


def get_my_unread_count(db: Session, user_id: int):
    return repository.get_unread_count(db, user_id)


def mark_notification_as_read(
    db: Session,
    notification_id: int,
    user_id: int
):
    notification = repository.get_notification(
        db, notification_id
    )

    if not notification or notification.user_id != user_id:
        raise HTTPException(404, "Notification not found.")

    notification.is_read = True
    db.commit()
    db.refresh(notification)

    return notification


def mark_all_notifications_as_read(db: Session, user_id: int):
    return repository.mark_all_as_read(db, user_id)