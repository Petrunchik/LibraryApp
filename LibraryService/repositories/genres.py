from typing import Sequence

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from models.genres import Genre


class GenreRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db


    async def get_genres(self, skip: int, limit: int) -> Sequence[Genre | None]:
        genres = await self.db.scalars(select(Genre).offset(skip).limit(limit))
        return genres.all()


    async def get_genre(self, genre_id: int) -> Genre | None:
        genre = await self.db.scalar(select(Genre).where(Genre.id == genre_id))
        if genre is None:
            return None
        return genre


    async def add_genre(self, genre_data: dict) -> Genre:
        genre = Genre(**genre_data)
        self.db.add(genre)
        await self.db.commit()
        await self.db.refresh(genre)
        return genre


    async def edit_genre(self, genre_id: int, genre_data: dict) -> Genre | None:
        genre = await self.db.execute(
            update(Genre)
            .where(Genre.id == genre_id)
            .values(**genre_data)
            .returning(Genre)
        )
        result = genre.scalar_one_or_none()
        if result is None:
            return None
        await self.db.commit()
        return result


    async def delete_genre(self, genre_id: int) -> bool:
        result = await self.db.execute(delete(Genre).where(Genre.id == genre_id).returning(Genre))
        await self.db.commit()
        return result.scalar_one_or_none() is not None
