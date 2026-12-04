from uuid import UUID
from typing import Sequence
from datetime import datetime, timedelta

from schemas.reservations import ReservationData, ReservationResponse, QueuePositionResponse
from schemas.reservations_history import ReservationHistoryData, ReservationHistoryReason, ReservationHistoryResponse
from models.reservations import ReservationStatus, Reservation
from integrations.client import LibraryGRCPClient
from integrations.library_grpc import client_pb2
from settings import get_settings


settings = get_settings()


class UserHasLimit(Exception):
    """Пользователь достиг максимального лимита активных бронирований"""


class ReservationNotFound(Exception):
    """Бронирование не найдено"""


class WaitingReaderNotFound(Exception):
    """Пользователь в очереди не найден"""


class BookCopyUnavailable(Exception):
    """Экземпляр недоступен"""


class ReservationService:
    def __init__(self, reservation_repo, reservation_history_repo) -> None:
        self.reservation_repo = reservation_repo
        self.reservation_history_repo = reservation_history_repo


    async def __add_to_reservation_history(
            self, 
            reservation_id: UUID, 
            old_status: ReservationStatus | None, 
            new_status: ReservationStatus, 
            reason: ReservationHistoryReason,
    ) -> None:
        reservation_history_data = ReservationHistoryData(
            reservation_id=reservation_id,
            old_status=old_status,
            new_status=new_status,
            reason=reason,
        )
        await self.reservation_history_repo.add_reservation_history(reservation_history_data.model_dump())


    async def get_my_reservation(self, user_public_id: str, skip: int, limit: int) -> Sequence[ReservationResponse]:
        reservations = await self.reservation_repo.get_all_reservations_by_user_public_id(user_public_id, skip, limit)
        return reservations


    async def get_reservations_history(self, skip: int, limit: int, user_public_id: str) -> Sequence[ReservationHistoryResponse]:
        reservation = await self.reservation_history_repo.get_reservations_history(skip, limit, user_public_id)
        return reservation


    async def get_queue_position(self, book_public_id: str, user_public_id: str) -> QueuePositionResponse:
        reservation = await self.reservation_repo.get_reservation_by_public_id(book_public_id, user_public_id)
        if reservation is None:
            raise ReservationNotFound("Бронирование не найдено")
        if reservation.status == ReservationStatus.READY:
            queue_reservation_position = 1
        else:
            queue_reservation_position = await self.reservation_repo.get_queue_position(reservation)
        return QueuePositionResponse(
            reservation_id=reservation.id,
            book_public_id=book_public_id,
            position=queue_reservation_position,
            reservation_status=reservation.status,
        )


    async def __reservation_book_copy(self, user_public_id: str, book_public_id: str) -> ReservationData:
        client = LibraryGRCPClient()
        data: dict[str, object] = {"user_public_id": user_public_id, "book_public_id": book_public_id}
        try:
            book_copy = await client.reserve_book_copy(book_public_id)
            if book_copy.result == client_pb2.RESERVATION_COMPLETED:
                data.update({
                    "book_copy_id": book_copy.book_copy_id,
                    "status": ReservationStatus.READY,
                    "expires_at": datetime.now() + timedelta(days=settings.reservation_expiry_period_days),
                    "assigned_at": datetime.now(),
                })
            elif book_copy.result == client_pb2.RESERVATION_FAILED:
                data["status"]=ReservationStatus.WAITING
            else:
                raise RuntimeError(f"Неизвестный результат резервирования: {book_copy.result}")
        finally:
            await client.close()
        reservation_data = ReservationData.model_validate(data)
        return reservation_data


    async def __add_to_queue(self, user_public_id: str, book_public_id: str) -> ReservationResponse:
        reservation_data = ReservationData(
            user_public_id=user_public_id,
            book_public_id=book_public_id,
            status=ReservationStatus.WAITING
        )
        reservation = await self.reservation_repo.create_reservation(reservation_data.model_dump())
        await self.__add_to_reservation_history(
            reservation_id=reservation.id,
            old_status=None,
            new_status=ReservationStatus.WAITING,
            reason=ReservationHistoryReason.COPY_UNAVAILABLE,
        )
        return reservation


    async def asign_available_copy(self, book_public_id: str) -> ReservationResponse:
        first_waiting_reader = await self.reservation_repo.get_first_waiting_reservation(book_public_id)
        if first_waiting_reader is None:
            raise WaitingReaderNotFound("Пользователь в очереди не найден")
        reservation = await self.__reservation_book_copy(user_public_id=first_waiting_reader.user_public_id, book_public_id=book_public_id)
        if reservation.status == ReservationStatus.WAITING:
            raise BookCopyUnavailable("Экземпляр недоступен")
        updated_reservation = await self.reservation_repo.update_reservation_data(
            reservation_id=first_waiting_reader.id, 
            update_data=reservation.model_dump()
        )
        if updated_reservation is None:
            raise ReservationNotFound("Бронирование не найдено")
        await self.__add_to_reservation_history(
            reservation_id=first_waiting_reader.id,
            old_status=ReservationStatus.WAITING,
            new_status=updated_reservation.status,
            reason=ReservationHistoryReason.COPY_ASSIGNED,
        )
        return updated_reservation
    

    async def create_reservation(self, user_public_id: str, book_public_id: str) -> ReservationResponse:
        user_active_reservation = await self.reservation_repo.get_active_reservation(user_public_id, book_public_id)
        if user_active_reservation:
            return user_active_reservation
        if await self.reservation_repo.has_reservation_limit(user_public_id):
            raise UserHasLimit("Пользователь достиг максимального лимита активных бронирований")
        waiting_reservation_queue = await self.reservation_repo.has_waiting_reservation(book_public_id)
        if waiting_reservation_queue:
            reservation = await self.__add_to_queue(user_public_id=user_public_id, book_public_id=book_public_id)
            return reservation
        reservation_book_copy = await self.__reservation_book_copy(user_public_id=user_public_id, book_public_id=book_public_id)
        if reservation_book_copy.status == ReservationStatus.READY:
            reservation = await self.reservation_repo.create_reservation(reservation_book_copy.model_dump())
            await self.__add_to_reservation_history(
                reservation_id=reservation.id,
                old_status=None,
                new_status=ReservationStatus.READY,
                reason=ReservationHistoryReason.RESERVATION_CREATED,
            )
            return reservation
        else:
            reservation = await self.__add_to_queue(user_public_id=user_public_id, book_public_id=book_public_id)
            return reservation            


    async def cancel_reservation(self, reservation_id: UUID, user_public_id: str) -> ReservationResponse:
        result = await self.reservation_repo.cancel_reservation(reservation_id, user_public_id)
        if result is None:
            raise ReservationNotFound("Бронирование не найдено")
        old_status, reservation = result
        await self.__add_to_reservation_history(
            reservation_id=reservation.id,
            old_status=old_status,
            new_status=reservation.status,
            reason=ReservationHistoryReason.CANCELLED_BY_USER
        )
        return reservation