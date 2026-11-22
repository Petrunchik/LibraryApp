from enum import Enum
from uuid import UUID

from pydantic import BaseModel

class BookCopyStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    RESERVED = "RESERVED"
    LOANED = "LOANED"
    LOST = "LOST"


class BookCopyResponse(BaseModel):
    id: UUID
    status: BookCopyStatus
    inventory_number: str
    book_public_id: str
    is_active: bool


class AddBookCopy(BaseModel):
    status: BookCopyStatus
    book_public_id: str


class EditBookCopy(BaseModel):
    status: BookCopyStatus
    book_public_id: str
