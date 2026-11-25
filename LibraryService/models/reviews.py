from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from core.database import Base


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (CheckConstraint("grade BETWEEN 1 AND 5", name="grade_range"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    grade: Mapped[int]
    reader_public_id: Mapped[str]
    book_public_id: Mapped[str] = mapped_column(ForeignKey("books.book_public_id"))
