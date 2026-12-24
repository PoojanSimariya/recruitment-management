from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.notification import Notification


def create_notification(db: Session, data: dict):
    notification = Notification(**data)
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification


def get_user_notifications(db: Session, user_id: int):
    statement = (
        select(Notification)
        .where(Notification.user_id == user_id)
        .order_by(Notification.created_at.desc())
    )
    return db.scalars(statement).all()


def get_notification(db: Session, notification_id: int):
    statement = select(Notification).where(
        Notification.id == notification_id
    )
    return db.scalar(statement)


def get_unread_count(db: Session, user_id: int):
    statement = select(func.count(Notification.id)).where(
        Notification.user_id == user_id,
        Notification.is_read.is_(False)
    )
    return db.scalar(statement) or 0


def mark_all_as_read(db: Session, user_id: int):
    statement = select(Notification).where(
        Notification.user_id == user_id,
        Notification.is_read.is_(False)
    )

    notifications = db.scalars(statement).all()

    for notification in notifications:
        notification.is_read = True

    db.commit()
    return len(notifications)