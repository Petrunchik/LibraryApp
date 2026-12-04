from typing import List
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status, Request

from schemas.book_copies import BookCopyResponse, AddBookCopy, EditBookCopy
from schemas.events import DefaultMessage, BookCopyEventPayload
from core.dependencies import get_book_copy_service
from services.book_copies import BookCopyService, BookCopyNotFound, BookNotFound

router = APIRouter(
    prefix="/book-copies",
    tags=["book-copies"]
)

@router.get("/", response_model=List[BookCopyResponse])
async def get_book_copies(skip: int = 0, limit: int = 20, book_copy_service: BookCopyService = Depends(get_book_copy_service)):
    """
    Функция для получения всех экземпляров книг
    """
    book_copies = await book_copy_service.get_book_copies(skip, limit)
    return book_copies


@router.get("/book", response_model=List[BookCopyResponse])
async def get_book_copies_by_book(
    book_public_id: str,
    skip: int = 0,
    limit: int = 20,
    book_copy_service: BookCopyService = Depends(get_book_copy_service)
):
    """
    Функция для получения экземпляров книги
    """
    try:
        book_copies = await book_copy_service.get_book_copies_by_book_public_id(book_public_id, skip, limit)
    except BookNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Книга не найдена")
    return book_copies


@router.post("/add", response_model=BookCopyResponse)
async def add_book_copy(
    book_data: AddBookCopy,
    request: Request,
    book_copy_service: BookCopyService = Depends(get_book_copy_service)
):
    """
    Функция для добавления экземпляра книги
    """
    try:
        book_copy = await book_copy_service.add_book_copy(book_data)
        message_body = DefaultMessage(
            event_id=uuid4(),
            payload=BookCopyEventPayload(book_public_id=book_copy.book_public_id)
        )
        await request.app.state.rabbit_mq.publish_message(message=message_body, routing_key="book_copy.added")
    except BookNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Книга не найдена")
    return book_copy


@router.put("/edit", response_model=BookCopyResponse)
async def edit_book_copy(
    inventory_number: str,
    book_data: EditBookCopy,
    book_copy_service: BookCopyService = Depends(get_book_copy_service)
):
    """
    Функция для изменения экземпляра книги
    """
    try:
        book_copy = await book_copy_service.edit_book_copy(inventory_number, book_data)
    except BookCopyNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Экземпляр книги не найден")
    return book_copy


@router.delete("/delete")
async def delete_book_copy(
    inventory_number: str,
    book_copy_service: BookCopyService = Depends(get_book_copy_service)
):
    """
    Функция для удаления экземпляра книги
    """
    try:
        await book_copy_service.delete_book_copy(inventory_number)
    except BookCopyNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Экземпляр книги не найден")
    return {"message": "Экземпляр книги удален"}
