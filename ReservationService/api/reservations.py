from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from schemas.reservations import ReservationResponse, QueuePositionResponse
from schemas.reservations_history import ReservationHistoryResponse
from schemas.users import UserTokenData, UserRole
from services.reservations import ReservationService, UserHasLimit, ReservationNotFound
from core.dependencies import get_reservation_service
from core.security import get_current_user

router = APIRouter(
    prefix="/reservations",
    tags=["reservations"]
)

@router.get("/my", response_model=List[ReservationResponse])
async def get_my_reservation(
    skip: int = 0,
    limit: int = 20,
    user: UserTokenData = Depends(get_current_user(UserRole.READER)),
    reservation_service: ReservationService = Depends(get_reservation_service),
):
    """
    Функция для получения бронирований пользователя
    """
    reservations = await reservation_service.get_my_reservation(user.user_public_id, skip, limit)
    return reservations


@router.get("/queue/position/{book_public_id}", response_model=QueuePositionResponse)
async def get_queue_position(
    book_public_id: str,
    user: UserTokenData = Depends(get_current_user(UserRole.READER)),
    reservation_service: ReservationService = Depends(get_reservation_service),
):
    """
    Функция для получения номера в очереди на бронирование
    """
    try:
        queue_reservation_position = await reservation_service.get_queue_position(book_public_id, user.user_public_id)
    except ReservationNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Бронирование не найдено")
    return queue_reservation_position


@router.post("/create", response_model=ReservationResponse)
async def create_reservation(
    book_public_id: str,
    user: UserTokenData = Depends(get_current_user(UserRole.READER)),
    reservation_service: ReservationService = Depends(get_reservation_service),
):
    """
    Функция для создания бронирования
    """
    try:
        reservation = await reservation_service.create_reservation(user.user_public_id, book_public_id)
    except UserHasLimit:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Пользователь достиг максимального лимита активных бронирований")
    return reservation


@router.delete("/cancel", response_model=ReservationResponse)
async def cancel_reservation(
    reservation_id: UUID, 
    user: UserTokenData = Depends(get_current_user(UserRole.READER)),
    reservation_service: ReservationService = Depends(get_reservation_service),
):
    """
    Функция для отмены бронирования
    """
    try:
        reservation = await reservation_service.cancel_reservation(reservation_id, user.user_public_id)
    except ReservationNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Бронирование не найдено")
    return reservation


@router.get("/history", response_model=List[ReservationHistoryResponse])
async def get_reservation_history(
    skip: int = 0,
    limit: int = 20,
    user: UserTokenData = Depends(get_current_user(UserRole.READER)),
    reservation_service: ReservationService = Depends(get_reservation_service),
):
    reservations = await reservation_service.get_reservations_history(skip, limit, user.user_public_id)
    return reservations