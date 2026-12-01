from contextlib import asynccontextmanager

from fastapi import FastAPI, APIRouter

from api import authors, book_copies, books, genres, loans, publishers, reviews
from grpc_server.server import GRPCServer

@asynccontextmanager
async def lifespan(app: FastAPI):
    grpc_service = GRPCServer()
    app.state.grpc = grpc_service
    try:
        await grpc_service.connect()
        await grpc_service.run()
        yield
    finally:
        try:
            await grpc_service.stop()
        finally:
            app.state.grpc = None


app = FastAPI(
    title="LibraryService",
    lifespan=lifespan,
)

library_router = APIRouter(
    prefix="/library"
)

library_router.include_router(authors.router)
library_router.include_router(book_copies.router)
library_router.include_router(books.router)
library_router.include_router(genres.router)
library_router.include_router(loans.router)
library_router.include_router(publishers.router)
library_router.include_router(reviews.router)

app.include_router(library_router)