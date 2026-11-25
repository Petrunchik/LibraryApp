from typing import Sequence
from uuid import UUID

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from models.books import Book
from models.reviews import Review


class ReviewRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db


    async def book_has_review_by_reader(self, reader_public_id: str, book_public_id: str) -> bool:
        review = await self.db.scalar(
            select(Review)
            .where(
                Review.book_public_id == book_public_id,
                Review.reader_public_id == reader_public_id
            )
        )
        return review is not None

    
    async def get_user_reviews(self, reader_public_id: str) -> Sequence[Review | None]:
        reviews = await self.db.scalars(
            select(Review).where(Review.reader_public_id == reader_public_id)
        )
        return reviews.all()


    async def get_book_reviews(self, book_public_id: str) -> Sequence[Review | None]:
        reviews = await self.db.scalars(
            select(Review)
            .where(Review.book_public_id == book_public_id)
        )
        return reviews.all()


    async def add_review(self, review_data: dict) -> Review:
        review = Review(**review_data)
        self.db.add(review)
        await self.db.commit()
        await self.db.refresh(review)
        return review


    async def edit_review(self, review_id: UUID, review_data: dict) -> Review | None:
        review = await self.db.execute(
            update(Review)
            .where(Review.id == review_id)
            .values(**review_data)
            .returning(Review)
        )
        result = review.scalar_one_or_none()
        if result is None:
            return None
        await self.db.commit()
        return result


    async def delete_review(self, review_id: UUID) -> bool:
        review = await self.db.execute(
            delete(Review).where(Review.id == review_id).returning(Review)
        )
        await self.db.commit()
        return review.scalar_one_or_none() is not None
