from uuid import UUID
from typing import Sequence
from datetime import datetime

from sqlalchemy import select, update, func
from sqlalchemy.ext.asyncio import AsyncSession

from models.reservations import Reservation, ReservationStatus
from settings import get_settings


settings = get_settings()

class ReservationRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db


    async def get_all_reservations_by_user_public_id(self, user_public_id: str, skip: int, limit: int) -> Sequence[Reservation]:
        reservations = await self.db.scalars(
            select(Reservation)
            .where(Reservation.user_public_id == user_public_id)
            .offset(skip)
            .limit(limit)
        )
        return reservations.all()


    async def has_reservation_limit(self, user_public_id: str) -> bool | None:
        reservations_count = await self.db.scalar(
            select(func.count())
            .select_from(Reservation)
            .where(
                Reservation.user_public_id == user_public_id,
                Reservation.status.in_([ReservationStatus.WAITING, ReservationStatus.READY]),
            )
        )
        if reservations_count is None:
            return None
        return reservations_count >= settings.reservation_limit



    async def update_reservation_data(self, reservation_id: UUID, update_data: dict) -> Reservation | None:
        reservation = await self.db.execute(
            update(Reservation)
            .where(
                Reservation.id == reservation_id,
                Reservation.assigned_at.is_(None),
                Reservation.status.in_([ReservationStatus.WAITING, ReservationStatus.READY]),
            )
            .values(update_data)
            .returning(Reservation)
        )
        result = reservation.scalar_one_or_none()
        if result is None:
            return None
        await self.db.commit()
        return result


    async def get_reservation_by_public_id(self, book_public_id: str, user_public_id: str) -> Reservation | None:
        reservation = await self.db.scalar(
            select(Reservation)
            .where(
                Reservation.book_public_id == book_public_id,
                Reservation.user_public_id == user_public_id,
                Reservation.status.in_([ReservationStatus.WAITING, ReservationStatus.READY])
            )
        )
        if reservation is None:
            return None
        return reservation

    
    async def get_queue_position(self, reservation: Reservation) -> int | None:
        queue_reservation_position = await self.db.scalar(
            select(func.count())
            .select_from(Reservation)
            .where(
                Reservation.book_public_id == reservation.book_public_id,
                Reservation.status == ReservationStatus.WAITING,
                Reservation.created_at < reservation.created_at,
            )
        )
        if queue_reservation_position is None:
            return None
        return queue_reservation_position + 1


    async def create_reservation(self, reservation_data: dict) -> Reservation:
        reservation = Reservation(**reservation_data)
        self.db.add(reservation)
        await self.db.commit()
        await self.db.refresh(reservation)
        return reservation


    async def cancel_reservation(self, reservation_id: UUID, user_public_id: str) -> tuple[ReservationStatus, Reservation] | None:
        reservation = await self.db.scalar(
            select(Reservation)
            .where(
                Reservation.id == reservation_id,
                Reservation.user_public_id == user_public_id,
                Reservation.status.in_([ReservationStatus.READY, ReservationStatus.WAITING])
            )
        )
        if reservation is None:
            return None
        old_status = reservation.status
        reservation.status = ReservationStatus.CANCELLED
        reservation.cancelled_at = datetime.now()
        await self.db.commit()
        await self.db.refresh(reservation)
        return old_status, reservation


    async def get_active_reservation(self, user_public_id: str, book_public_id: str) -> Reservation | None:
        active_reservation = await self.db.scalar(
            select(Reservation)
            .where(
                Reservation.user_public_id == user_public_id,
                Reservation.book_public_id == book_public_id,
                Reservation.status.in_([ReservationStatus.WAITING, ReservationStatus.READY])
            )
        )
        if active_reservation is None:
            return None
        return active_reservation


    async def get_first_waiting_reservation(self, book_public_id: str) -> Reservation | None:
        reservation = await self.db.scalar(
            select(Reservation)
            .where(
                Reservation.book_public_id == book_public_id,
                Reservation.status == ReservationStatus.WAITING
            )
            .order_by(Reservation.created_at.asc(), Reservation.id.asc())
            .limit(1)
        )
        if reservation is None:
            return None
        return reservation


    async def has_waiting_reservation(self, book_public_id: str) -> bool:
        waiting_reservation = await self.db.scalar(
            select(Reservation)
            .where(
                Reservation.book_public_id == book_public_id,
                Reservation.status == ReservationStatus.WAITING
            )
        )
        return waiting_reservation is not None