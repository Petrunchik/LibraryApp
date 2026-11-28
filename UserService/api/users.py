from fastapi import APIRouter, Depends, HTTPException, status

from schemas.users import UserResponse, UserRoleUpdateRequest, UserBlockRequest, UserTokenData

from core.dependencies import get_user_service
from core.security import get_current_user_data
from services.users import UserService, UserNotFound
from models.users import UserRole

router = APIRouter(
    prefix="/users",
    tags=["users"]
)

@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: UserTokenData = Depends(get_current_user_data), 
    user_service: UserService = Depends(get_user_service)
):
    """
    Функция для получения информации о текущем пользователе
    """
    try:
        user = await user_service.get_user_info(current_user.user_public_id)
    except UserNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")
    return user


@router.get("/info", response_model=UserResponse)
async def get_user_info(
    user_public_id: str,
    current_user: UserTokenData = Depends(get_current_user_data),
    user_service: UserService = Depends(get_user_service),
):
    """
    Функция для получения информации о пользователе по ID
    """
    try:
        if current_user.role == UserRole.READER:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Этот метод недоступен читателю"
            )
        user = await user_service.get_user_info(user_public_id)
    except UserNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")
    return user


@router.post("/update/role", response_model=UserResponse)
async def update_user_role(
    request: UserRoleUpdateRequest,
    user_service: UserService = Depends(get_user_service),
    current_user: UserTokenData = Depends(get_current_user_data),
):
    """
    Функция для обновления роли пользователя
    """
    try:
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Этот метод доступен только администратору"
            )
        user = await user_service.update_user_role(request.user_public_id, request.role)
    except UserNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")
    return user


@router.post("/block", response_model=UserResponse)
async def block_user(
    request: UserBlockRequest,
    user_service: UserService = Depends(get_user_service),
    current_user: UserTokenData = Depends(get_current_user_data),
):
    """
    Функция для блокировки/разблокировки пользователя по ID
    """
    try:
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Этот метод доступен только администратору"
            )        
        user = await user_service.block_user(request.user_public_id, request.reason)
    except UserNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")
    return user