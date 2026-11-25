from typing import Sequence
from uuid import UUID

from schemas.reviews import ReviewResponse, EditReview, AddReview
from .books import BookNotFound

class ReviewNotFound(Exception):
    """Оценка не найдена"""
    pass


class ReviewAlreadyBeenLeft(Exception):
    """Оценка уже оставлена"""
    pass


class ReviewService:
    def __init__(self, review_repo, book_repo) -> None:
        self.review_repo = review_repo
        self.book_repo = book_repo


    async def get_user_reviews(self, reader_public_id: str) -> Sequence[ReviewResponse]:
        reviews = await self.review_repo.get_user_reviews(reader_public_id)
        return reviews


    async def get_book_reviews(self, book_public_id: str) -> Sequence[ReviewResponse]:
        reviews = await self.review_repo.get_book_reviews(book_public_id)
        return reviews


    async def add_review(self, reader_public_id: str, review_data: AddReview) -> ReviewResponse:
        book = await self.book_repo.get_book_by_public_id(review_data.book_public_id)
        if book is None:
            raise BookNotFound("Книга не найдена")
        
        user_has_review = await self.review_repo.book_has_review_by_reader(reader_public_id, review_data.book_public_id)
        if user_has_review:
            raise ReviewAlreadyBeenLeft("Оценка уже оставлена")
        
        review_data_dict = review_data.model_dump()
        review_data_dict["reader_public_id"] = reader_public_id
        review = await self.review_repo.add_review(review_data_dict)
        return review


    async def edit_review(self, review_id: UUID, review_data: EditReview) -> ReviewResponse:
        review = await self.review_repo.edit_review(
            review_id,
            review_data.model_dump(exclude_none=True)
        )
        if review is None:
            raise ReviewNotFound("Оценка не найдена")
        return review


    async def delete_review(self, review_id: UUID) -> bool:
        review = await self.review_repo.delete_review(review_id)
        if review is False:
            raise ReviewNotFound("Оценка не найдена")
        return review
