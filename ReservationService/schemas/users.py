from pydantic import BaseModel

from enum import Enum


class UserRole(str, Enum):
    READER = "reader"
    MANAGER = "manager"
    ADMIN = "admin"


class UserTokenData(BaseModel):
    user_public_id: str
    role: UserRole