from typing import Sequence

from schemas.genres import GenreResponse, AddGenre, EditGenre


class GenreNotFound(Exception):
    """Жанр не найден"""
    pass


class GenreService:
    def __init__(self, genre_repo) -> None:
        self.genre_repo = genre_repo


    async def get_genres(self, skip: int, limit: int) -> Sequence[GenreResponse]:
        genres = await self.genre_repo.get_genres(skip, limit)
        return genres


    async def get_genre(self, genre_id: int) -> GenreResponse:
        genre = await self.genre_repo.get_genre(genre_id)
        if genre is None:
            raise GenreNotFound("Жанр не найден")
        return genre


    async def add_genre(self, genre_data: AddGenre) -> GenreResponse:
        genre = await self.genre_repo.add_genre(genre_data.model_dump())
        return genre


    async def edit_genre(self, genre_id: int, genre_data: EditGenre) -> GenreResponse:
        genre = await self.genre_repo.edit_genre(genre_id, genre_data.model_dump(exclude_none=True))
        if genre is None:
            raise GenreNotFound("Жанр не найден")
        return genre


    async def delete_genre(self, genre_id: int) -> bool:
        genre = await self.genre_repo.delete_genre(genre_id)
        if genre is False:
            raise GenreNotFound("Жанр не найден")
        return genre
