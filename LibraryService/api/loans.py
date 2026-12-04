from typing import List
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status, Request

from schemas.loans import LoanResponse, LoanIssue
from schemas.events import DefaultMessage, BookCopyEventPayload
from core.dependencies import get_loans_service
from services.loans import (LoanService, LoanNotFound, LoanUnavailable, 
                            ReturnFailed, LoanLimit, BookCopyUnavailable)
from services.book_copies import BookCopyNotFound

router = APIRouter(
    prefix="/loans",
    tags=["loans"]
)

@router.get("/user", response_model=List[LoanResponse])
async def get_user_loans(
    user_public_id: str,
    skip: int = 0,
    limit: int = 100,
    loan_service: LoanService = Depends(get_loans_service)
):
    """
    Функция для получения выдач пользователя
    """
    loans = await loan_service.get_loans_by_user_public_id(user_public_id, skip, limit)
    return loans


@router.get("/info", response_model=LoanResponse)
async def get_loan_info(loan_id: UUID, loan_service: LoanService = Depends(get_loans_service)):
    """
    Функция для получения информации о выдаче
    """
    try:
        loan = await loan_service.get_loan_info(loan_id)
    except LoanNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Выдача не найдена")
    return loan


@router.post("/issue", response_model=LoanResponse)
async def issue_book(
    loan_data: LoanIssue,
    loan_service: LoanService = Depends(get_loans_service)
):
    """
    Функция для выдачи книги пользователю
    """
    try:
        loan = await loan_service.issue_book(loan_data)
    except LoanUnavailable:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Выдача недоступна")
    except BookCopyNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Экземпляр не найден")
    except LoanLimit:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Достигнут лимит выданных книг")
    except BookCopyUnavailable:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Книга недоступна для выдачи")
    return loan


@router.post("/return", response_model=LoanResponse)
async def return_book(book_copy_inventory_number: str, user_public_id: str, request: Request, loan_service: LoanService = Depends(get_loans_service)):
    """
    Функция для возврата книги
    """
    try:
        book_public_id, returned_loan = await loan_service.return_book(book_copy_inventory_number, user_public_id)
        message_body = DefaultMessage(
            event_id=uuid4(),
            payload=BookCopyEventPayload(book_public_id=book_public_id)
        )
        await request.app.state.rabbit_mq.publish_message(message=message_body, routing_key="book_copy.added")
    except ReturnFailed:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Выдача не найдена")
    except BookCopyNotFound:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, 
            detail="Невозможно вернуть экземпляр в текущем состоянии"
        )
    return returned_loan
