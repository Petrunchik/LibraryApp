from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from core.database import Base


class Loan(Base):
    __tablename__ = "loans"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    loaned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    book_copy_inventory_number: Mapped[str] = mapped_column(ForeignKey("book_copies.inventory_number"))
    returned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    user_public_id: Mapped[str]
    issued_by: Mapped[str]
    accepted_by: Mapped[str | None]
