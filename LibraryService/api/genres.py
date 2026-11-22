from typing import List

from fastapi import APIRouter, Depends, HTTPException, status

from schemas.genres import GenreResponse, AddGenre, EditGenre
from core.dependencies import get_genre_service
from services.genres import GenreService, GenreNotFound

router = APIRouter(
    prefix="/genres",
    tags=["genres"]
)


@router.get("/", response_model=List[GenreResponse])
async def get_genres(skip: int = 0, limit: int = 20, genre_service: GenreService = Depends(get_genre_service)):
    """
    Функция для получения всех жанров
    """
    genres = await genre_service.get_genres(skip, limit)
    return genres


@router.get("/info", response_model=GenreResponse)
async def get_genre(genre_id: int, genre_service: GenreService = Depends(get_genre_service)):
    """
    Функция для получения информации о жанре
    """
    try:
        genre = await genre_service.get_genre(genre_id)
    except GenreNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Жанр не найден")
    return genre


@router.post("/add", response_model=GenreResponse)
async def add_genre(genre_data: AddGenre, genre_service: GenreService = Depends(get_genre_service)):
    """
    Функция для добавления жанра
    """
    genre = await genre_service.add_genre(genre_data)
    return genre


@router.put("/edit", response_model=GenreResponse)
async def edit_genre(
    genre_id: int,
    genre_data: EditGenre,
    genre_service: GenreService = Depends(get_genre_service)
):
    """
    Функция для изменения жанра
    """
    try:
        genre = await genre_service.edit_genre(genre_id, genre_data)
    except GenreNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Жанр не найден")
    return genre


@router.delete("/delete")
async def delete_genre(genre_id: int, genre_service: GenreService = Depends(get_genre_service)):
    """
    Функция для удаления жанра
    """
    try:
        await genre_service.delete_genre(genre_id)
    except GenreNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Жанр не найден")
    return {"message": "Жанр удален"}
