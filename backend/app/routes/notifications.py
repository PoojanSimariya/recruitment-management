from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, require_role
from app.database.connection import get_db
from app.schemas.notification import (
    NotificationCreate,
    NotificationResponse,
    UnreadNotificationCount,
)
from app.services import notification_service

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.post(
    "/",
    response_model=NotificationResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role("admin"))]
)
def create_notification(
    data: NotificationCreate,
    db: Session = Depends(get_db)
):
    return notification_service.create_notification(db, data)


@router.get("/", response_model=list[NotificationResponse])
def get_my_notifications(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return notification_service.get_my_notifications(
        db, current_user.id
    )


@router.get("/unread-count", response_model=UnreadNotificationCount)
def get_unread_count(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    count = notification_service.get_my_unread_count(
        db, current_user.id
    )
    return {"unread_count": count}


@router.patch("/read-all")
def mark_all_as_read(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    count = notification_service.mark_all_notifications_as_read(
        db, current_user.id
    )
    return {
        "message": "All notifications marked as read.",
        "updated_count": count
    }


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
def mark_as_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return notification_service.mark_notification_as_read(
        db,
        notification_id,
        current_user.id
    )