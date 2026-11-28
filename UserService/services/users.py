from schemas.users import UserResponse
from core.user_role import UserRole

class UserNotFound(Exception):
    """Пользователь не найден"""
    pass


class UserService:
    def __init__(self, user_repo) -> None:
        self.user_repo = user_repo


    async def get_user_info(self, user_public_id: str) -> UserResponse:
        user = await self.user_repo.get_user_by_public_id(user_public_id)
        if user is None:
            raise UserNotFound("Пользователь не найден")
        return user


    async def update_user_role(self, user_public_id: str, user_role: UserRole) -> UserResponse:
        user = await self.user_repo.update_user_role(user_public_id, user_role)
        if user is None:
            raise UserNotFound("Пользователь не найден")
        return user


    async def block_user(self, user_public_id: str, reason: str) -> UserResponse:
        user = await self.user_repo.block_user(user_public_id, reason)
        if user is None:
            raise UserNotFound("Пользователь не найден")
        return user