from collections.abc import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from .database import async_session_maker
from repositories.reservations import ReservationRepository
from services.reservations import ReservationService
from repositories.reservations_history import ReservationHistoryRespository


async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Предоставляет асинхронную сессию SQLAlchemy для работы с базой данных PostgreSQL.
    """
    async with async_session_maker() as session:
        yield session

async def get_reservation_repository(db: AsyncSession = Depends(get_async_db)) -> ReservationRepository:
    return ReservationRepository(db=db)


async def get_reservation_history_repository(db: AsyncSession = Depends(get_async_db)) -> ReservationHistoryRespository:
    return ReservationHistoryRespository(db=db)


async def get_reservation_service(
    reservation_repo: ReservationRepository = Depends(get_reservation_repository),
    reservation_history_repo: ReservationHistoryRespository = Depends(get_reservation_history_repository)
) -> ReservationService:
    return ReservationService(reservation_repo=reservation_repo, reservation_history_repo=reservation_history_repo)