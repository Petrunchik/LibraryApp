from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

class LoanResponse(BaseModel):
    id: UUID
    loaned_at: datetime
    book_copy_inventory_number: str
    returned_at: datetime | None
    user_public_id: str
    issued_by: str
    accepted_by: str | None

    model_config=ConfigDict(from_attributes=True)


class LoanIssue(BaseModel):
    book_copy_inventory_number: str
    user_public_id: str
    issued_by: str
