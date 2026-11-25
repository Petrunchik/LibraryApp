from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from schemas.reviews import ReviewResponse, EditReview, AddReview
from core.dependencies import get_review_service
from services.reviews import ReviewService, ReviewNotFound, ReviewAlreadyBeenLeft, BookNotFound

router = APIRouter(
    prefix="/reviews",
    tags=["reviews"]
)


@router.get("/user", response_model=List[ReviewResponse])
async def get_user_grade(
    user_public_id: str,
    review_service: ReviewService = Depends(get_review_service)
):
    """
    Функция для получения оценок пользователя
    """
    reviews = await review_service.get_user_reviews(user_public_id)
    return reviews


@router.get("/book", response_model=List[ReviewResponse])
async def get_book_grade(
    book_public_id: str,
    review_service: ReviewService = Depends(get_review_service)
):
    """
    Функция для получения оценок книги
    """
    reviews = await review_service.get_book_reviews(book_public_id)
    return reviews


@router.post("/add", response_model=ReviewResponse)
async def add_grade(
    reader_public_id: str,
    grade_data: AddReview,
    review_service: ReviewService = Depends(get_review_service)
):
    """
    Функция для добавления оценки
    """
    try:
        review = await review_service.add_review(reader_public_id, grade_data)
    except ReviewAlreadyBeenLeft:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Пользователь уже оставил оценку данной книге")
    except BookNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Книга не найдена")
    return review


@router.put("/edit", response_model=ReviewResponse)
async def edit_grade(
    review_id: UUID,
    grade_data: EditReview,
    review_service: ReviewService = Depends(get_review_service)
):
    """
    Функция для изменения оценки
    """
    try:
        review = await review_service.edit_review(review_id, grade_data)
    except ReviewNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Оценка не найдена")
    return review


@router.delete("/delete")
async def delete_grade(
    grade_id: UUID,
    review_service: ReviewService = Depends(get_review_service)
):
    """
    Функция для удаления оценки
    """
    try:
        await review_service.delete_review(grade_id)
    except ReviewNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Оценка не найдена")
    return {"message": "Оценка удалена"}
