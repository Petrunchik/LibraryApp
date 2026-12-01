from uuid import UUID
from enum import Enum
from datetime import datetime

from pydantic import BaseModel

from models.reservations import ReservationStatus


class ReservationHistoryReason(str, Enum):
    COPY_ASSIGNED = "COPY_ASSIGNED"
    CANCELLED_BY_USER = "CANCELLED_BY_USER"
    CANCELLED_BY_MANAGER = "CANCELLED_BY_MANAGER"
    PICKUP_TIMEOUT = "PICKUP_TIMEOUT"
    BOOK_ISSUED = "BOOK_ISSUED"
    COPY_UNAVAILABLE = "COPY_UNAVAILABLE"
    RESERVATION_CREATED = "RESERVATION_CREATED"


class ReservationHistoryData(BaseModel):
    reservation_id: UUID
    old_status: ReservationStatus | None
    new_status: ReservationStatus
    reason: ReservationHistoryReason


class ReservationHistoryResponse(BaseModel):
    id: UUID
    reservation_id: UUID
    old_status: ReservationStatus | None
    new_status: ReservationStatus
    changed_at: datetime
    reason: ReservationHistoryReason