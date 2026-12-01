from uuid import UUID
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from models.reservations import ReservationStatus

class ReservationResponse(BaseModel):
    id: UUID
    user_public_id: str
    book_public_id: str
    book_copy_id: UUID | None
    status: ReservationStatus
    queue_position: int | None = None
    created_at: datetime
    expires_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class QueuePositionResponse(BaseModel):
    reservation_id: UUID
    book_public_id: str
    position: int
    reservation_status: ReservationStatus


class ReservationData(BaseModel):
    user_public_id: str
    book_public_id: str
    book_copy_id: UUID | None = None
    status: ReservationStatus | None = None
    expires_at: datetime | None = None
    assigned_at: datetime | None = None
    cancelled_at: datetime | None = None