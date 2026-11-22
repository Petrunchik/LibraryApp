from typing import Sequence
from uuid import UUID

from schemas.book_copies import BookCopyResponse, AddBookCopy, EditBookCopy


class BookCopyNotFound(Exception):
    """Экземпляр книги не найден"""
    pass


class BookNotFound(Exception):
    """Книга не найдена"""
    pass


class BookCopyService:
    def __init__(self, book_copy_repo, book_repo) -> None:
        self.book_copy_repo = book_copy_repo
        self.book_repo = book_repo


    async def get_book_copies(self, skip: int, limit: int) -> Sequence[BookCopyResponse]:
        book_copies = await self.book_copy_repo.get_book_copies(skip, limit)
        return book_copies


    async def get_book_copies_by_book_public_id(self, book_public_id: str, skip: int, limit: int) -> Sequence[BookCopyResponse]:
        book = await self.book_repo.get_book_by_public_id(book_public_id)
        if book is None:
            raise BookNotFound("Книга не найдена")
        book_copies = await self.book_copy_repo.get_book_copies_by_book_public_id(book_public_id, skip, limit)
        return book_copies


    async def add_book_copy(self, book_data: AddBookCopy) -> BookCopyResponse:
        book = await self.book_repo.get_book_by_public_id(book_data.book_public_id)
        if book is None:
            raise BookNotFound("Книга не найдена")
        book_copy = await self.book_copy_repo.add_book_copy(book_data.model_dump())
        return book_copy


    async def edit_book_copy(self, inventory_number: str, book_data: EditBookCopy) -> BookCopyResponse:
        book_copy = await self.book_copy_repo.edit_book_copy(
            inventory_number,
            book_data.model_dump(exclude_none=True)
        )
        if book_copy is None:
            raise BookCopyNotFound("Экземпляр книги не найден")
        return book_copy


    async def delete_book_copy(self, inventory_number: str) -> bool:
        book_copy = await self.book_copy_repo.delete_book_copy(inventory_number)
        if book_copy is False:
            raise BookCopyNotFound("Экземпляр книги не найден")
        return book_copy
