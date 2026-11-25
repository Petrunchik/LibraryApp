from uuid import UUID

from pydantic import BaseModel, Field

class ReviewResponse(BaseModel):
    id: UUID
    grade: int
    reader_public_id: str
    book_public_id: str


class AddReview(BaseModel):
    grade: int = Field(le=5, ge=1, description="Оценка, от 1 до 5 включительно")
    book_public_id: str


class EditReview(BaseModel):
    grade: int = Field(le=5, ge=1, description="Оценка, от 1 до 5 включительно")
