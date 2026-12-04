from uuid import UUID
from typing import Sequence

from schemas.loans import LoanResponse, LoanIssue
from models.book_copies import BookCopyStatus


class LoanNotFound(Exception):
    """Выдача не найдена"""
    pass


class LoanUnavailable(Exception):
    """Выдача недоступна"""
    pass


class ReturnFailed(Exception):
    """Возврат не удался"""
    pass


class LoanLimit(Exception):
    """Достигнут лимит выданных книг"""
    pass


class BookCopyUnavailable(Exception):
    """Книга недоступна для выдачи"""
    pass


class LoanService:
    def __init__(self, loan_repo, book_copy_repo, uow) -> None:
        self.loan_repo = loan_repo
        self.book_copy_repo = book_copy_repo
        self.uow = uow


    async def get_loans_by_user_public_id(
            self,
            user_public_id: str,
            skip: int,
            limit: int
    ) -> Sequence[LoanResponse | None]:
        loans = await self.loan_repo.get_loans_by_user_public_id(user_public_id, skip, limit)
        return loans


    async def get_loan_info(self, loan_id: UUID) -> LoanResponse:
        loan = await self.loan_repo.get_loan_info(loan_id)
        if loan is None:
            raise LoanNotFound("Выдача не найдена")
        return loan


    async def issue_book(self, loan_data: LoanIssue) -> LoanResponse:
        async with self.uow as uow:
            loan_limit = await uow.loans.has_limit_active_loan(loan_data.user_public_id)
            if loan_limit:
                raise LoanLimit("Достигнут лимит выданных книг")
            
            book_copy = await uow.book_copies.change_book_copy_status(
                loan_data.book_copy_inventory_number,
                BookCopyStatus.LOANED,
                BookCopyStatus.AVAILABLE,
            )
            if book_copy is None:
                raise BookCopyUnavailable("Книга недоступна для выдачи")
            
            loan = await uow.loans.issue_book(loan_data.model_dump())
            return loan


    async def return_book(self, book_copy_inventory_number: str, user_public_id: str) -> tuple[str, LoanResponse]:
        async with self.uow as uow:
            returned_loan = await uow.loans.return_book(book_copy_inventory_number, user_public_id)
            if returned_loan is None:
                raise ReturnFailed("Выдача не найдена")
            book_copy = await uow.book_copies.change_book_copy_status(
                book_copy_inventory_number,
                BookCopyStatus.AVAILABLE,
                BookCopyStatus.LOANED
            )
            if book_copy is None:
                raise BookCopyUnavailable("Книга недоступна для выдачи")
            return book_copy.book_public_id, returned_loan