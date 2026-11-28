from sqlalchemy.ext.asyncio import AsyncSession

from repositories.loans import LoanRepository
from repositories.book_copies import BookCopyRepository


class LoanUnitOfWork:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.loans = LoanRepository(session)
        self.book_copies = BookCopyRepository(session)
        self._transaction = None

    async def __aenter__(self):
        self._transaction = self.session.begin()
        await self._transaction.__aenter__()
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        return await self._transaction.__aexit__(
            exc_type, exc_value, traceback
        )