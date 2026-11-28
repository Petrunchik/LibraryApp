from collections.abc import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from .database import async_session_maker
from repositories.books import BookRepository
from services.books import BookService

from repositories.publishers import PublisherRepository
from services.publishers import PublisherService

from repositories.authors import AuthorsRepository
from services.authors import AuthorService

from repositories.genres import GenreRepository
from services.genres import GenreService

from repositories.book_copies import BookCopyRepository
from services.book_copies import BookCopyService

from repositories.reviews import ReviewRepository
from services.reviews import ReviewService

from repositories.loans import LoanRepository
from services.loans import LoanService

from .loan_unit_of_work import LoanUnitOfWork


async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Предоставляет асинхронную сессию SQLAlchemy для работы с базой данных PostgreSQL.
    """
    async with async_session_maker() as session:
        yield session


async def get_books_repo(db: AsyncSession = Depends(get_async_db)) -> BookRepository:
    return BookRepository(db=db)


async def get_books_service(book_repo: AsyncSession = Depends(get_books_repo)) -> BookService:
    return BookService(book_repo=book_repo)


async def get_publishers_repo(db: AsyncSession = Depends(get_async_db)) -> PublisherRepository:
    return PublisherRepository(db=db)


async def get_publishers_service(publisher_repo: PublisherRepository = Depends(get_publishers_repo)) -> PublisherService:
    return PublisherService(publisher_repo=publisher_repo)


async def get_author_repository(db: AsyncSession = Depends(get_async_db)) -> AuthorsRepository:
    return AuthorsRepository(db=db)


async def get_author_service(author_repo: AuthorsRepository = Depends(get_author_repository)) -> AuthorService:
    return AuthorService(author_repo=author_repo)


async def get_genre_repository(db: AsyncSession = Depends(get_async_db)) -> GenreRepository:
    return GenreRepository(db=db)


async def get_genre_service(genre_repo: GenreRepository = Depends(get_genre_repository)) -> GenreService:
    return GenreService(genre_repo=genre_repo)


async def get_book_copy_repository(db: AsyncSession = Depends(get_async_db)) -> BookCopyRepository:
    return BookCopyRepository(db=db)


async def get_book_copy_service(
        book_copy_repo: BookCopyRepository = Depends(get_book_copy_repository),
        book_repo: AsyncSession = Depends(get_books_repo)
) -> BookCopyService:
    return BookCopyService(book_copy_repo=book_copy_repo, book_repo=book_repo)


async def get_review_repository(db: AsyncSession = Depends(get_async_db)) -> ReviewRepository:
    return ReviewRepository(db=db)


async def get_review_service(
    review_repo: ReviewRepository = Depends(get_review_repository),
    book_repo: BookRepository = Depends(get_books_repo)
) -> ReviewService:
    return ReviewService(review_repo=review_repo, book_repo=book_repo)


async def get_unit_of_work(db: AsyncSession = Depends(get_async_db)) -> LoanUnitOfWork:
    return LoanUnitOfWork(db)


async def get_loans_repository(db: AsyncSession = Depends(get_async_db)) -> LoanRepository:
    return LoanRepository(db=db)


async def get_loans_service(
        loan_repo: LoanRepository = Depends(get_loans_repository),
        book_copy_repo: BookCopyRepository = Depends(get_book_copy_repository),
        uow: LoanUnitOfWork = Depends(get_unit_of_work)
) -> LoanService:
    return LoanService(loan_repo=loan_repo, book_copy_repo=book_copy_repo, uow=uow)