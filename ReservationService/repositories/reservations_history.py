from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.reservation_history import ReservationHistory
from models.reservations import Reservation


class ReservationHistoryRespository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db


    async def add_reservation_history(self, reservation_history_data: dict) -> ReservationHistory:
        reservation = ReservationHistory(**reservation_history_data)
        self.db.add(reservation)
        await self.db.commit()
        await self.db.refresh(reservation)
        return reservation


    async def get_reservations_history(self, skip: int, limit: int, user_public_id: str) -> Sequence[ReservationHistory]:
        reservations = await self.db.scalars(
            select(ReservationHistory)
            .join(Reservation, ReservationHistory.reservation_id == Reservation.id)
            .where(Reservation.user_public_id == user_public_id)
            .offset(skip)
            .limit(limit)
        )
        return reservations.all()