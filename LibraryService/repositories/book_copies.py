from typing import Sequence

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.elements import ColumnElement

from models.book_copies import BookCopy, BookCopyStatus
from models.books import Book

class BookCopyRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db


    async def get_book_copies(self, skip: int, limit: int) -> Sequence[BookCopy | None]:
        book_copies = await self.db.scalars(
            select(BookCopy)
            .where(BookCopy.is_active == True)
            .offset(skip)
            .limit(limit)
        )
        return book_copies.all()


    async def get_book_copy_by_inventory_number(self, inventory_number: str) -> BookCopy | None:
        book_copy = await self.db.scalar(
            select(BookCopy)
            .where(
                BookCopy.inventory_number == inventory_number,
                BookCopy.is_active.is_(True)
            )
        )
        if book_copy is None:
            return None
        return book_copy


    async def change_book_copy_status(
        self, 
        inventory_number: str, 
        status: BookCopyStatus, 
        expected_status: BookCopyStatus | None = None,
    ) -> BookCopy | None:
        book_copy_filter: list[ColumnElement[bool]] = [BookCopy.is_active.is_(True)]

        if expected_status:
            book_copy_filter.append(BookCopy.status == expected_status)
        if inventory_number:
            book_copy_filter.append(BookCopy.inventory_number == inventory_number)

        book_copy = await self.db.execute(
            update(BookCopy)
            .where(*book_copy_filter)
            .values(status=status)
            .returning(BookCopy)
        )    
        result = book_copy.scalar_one_or_none()       
        if result is None:
            return None
        await self.db.flush()
        return result


    async def get_book_copies_by_book_public_id(
            self,
            book_public_id: str, 
            skip: int, 
            limit: int
    ) -> Sequence[BookCopy | None]:
        book_copies = await self.db.scalars(
            select(BookCopy)
            .join(Book, Book.book_public_id == BookCopy.book_public_id)
            .where(
                Book.book_public_id == book_public_id,
                Book.is_active == True,
                BookCopy.is_active == True
            )
            .offset(skip)
            .limit(limit)
        )
        return book_copies.all()


    async def add_book_copy(self, book_data: dict) -> BookCopy:
        book_copy = BookCopy(**book_data)
        self.db.add(book_copy)
        await self.db.commit()
        await self.db.refresh(book_copy)
        return book_copy


    async def edit_book_copy(self, inventory_number: str, book_data: dict) -> BookCopy | None:
        book_copy = await self.db.execute(
            update(BookCopy)
            .where(BookCopy.inventory_number == inventory_number, BookCopy.is_active == True)
            .values(**book_data)
            .returning(BookCopy)
        )
        result = book_copy.scalar_one_or_none()
        if result is None:
            return None
        await self.db.commit()
        return result


    async def delete_book_copy(self, inventory_number: str) -> bool:
        book_copy = await self.db.scalar(
            select(BookCopy).where(
                BookCopy.inventory_number == inventory_number,
                BookCopy.is_active == True
            )
        )
        if book_copy is None:
            return False
        book_copy.is_active = False
        await self.db.commit()
        return True


    async def reserve_available_copy(self, book_public_id: str) -> BookCopy | None:
        result = await self.db.execute(
            select(BookCopy)
            .where(
                BookCopy.book_public_id == book_public_id,
                BookCopy.status == BookCopyStatus.AVAILABLE,
                BookCopy.is_active.is_(True),
            )
            .order_by(BookCopy.id)
            .with_for_update(skip_locked=True)
            .limit(1)
        )

        book_copy = result.scalar_one_or_none()
        if book_copy is None:
            return None

        book_copy.status = BookCopyStatus.RESERVED
        await self.db.flush()
        return book_copy
