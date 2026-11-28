from uuid import UUID
from typing import Sequence
from datetime import datetime, timezone

from sqlalchemy import select, update, func
from sqlalchemy.ext.asyncio import AsyncSession

from models.loans import Loan
from settings import get_settings


settings = get_settings()

class LoanRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db


    async def get_loans_by_user_public_id(
            self,
            user_public_id: str,
            skip: int,
            limit: int
    ) -> Sequence[Loan | None]:
        loans = await self.db.scalars(
            select(Loan)
            .where(Loan.user_public_id == user_public_id)
            .offset(skip)
            .limit(limit)
            .order_by(Loan.returned_at)
        )
        return loans.all()


    async def get_loan_info(self, loan_id: UUID) -> Loan | None:
        loan = await self.db.scalar(
            select(Loan)
            .where(Loan.id == loan_id)
        )
        if loan is None:
            return None
        return loan


    async def issue_book(self, loan_data: dict) -> Loan:
        loan = Loan(**loan_data)
        self.db.add(loan)
        await self.db.flush()
        await self.db.refresh(loan)
        return loan


    async def return_book(self, book_copy_inventory_number: str, user_public_id: str) -> Loan | None:
        loan = await self.db.execute(
            update(Loan)
            .where(
                Loan.book_copy_inventory_number == book_copy_inventory_number,
                Loan.returned_at.is_(None)
            )
            .values(accepted_by=user_public_id, returned_at=datetime.now(timezone.utc))
            .returning(Loan)
        )
        result = loan.scalar_one_or_none()
        if result is None:
            return None
        await self.db.flush()
        return result


    async def has_limit_active_loan(self, user_public_id: str) -> bool:
        user_loans_counter = await self.db.scalars(
            select(func.count())
            .select_from(Loan)
            .where(
                Loan.user_public_id == user_public_id,
                Loan.returned_at.is_(None)
            )
        )
        return user_loans_counter.one() >= settings.loan_limit