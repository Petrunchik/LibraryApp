from contextlib import asynccontextmanager

from fastapi import FastAPI, APIRouter

from api import authors, book_copies, books, genres, loans, publishers, reviews
from grpc_server.server import GRPCServer
from services.RabbitMQ import RabbitMQService
from settings import get_settings

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    grpc_service = GRPCServer()
    rabbit_mq = RabbitMQService(settings.rabbitmq_url)
    app.state.grpc = grpc_service
    app.state.rabbit_mq = rabbit_mq
    try:
        await rabbit_mq.connect()
        await grpc_service.connect()
        await grpc_service.run()
        yield
    finally:
        try:
            await grpc_service.stop()
            await rabbit_mq.close()
        finally:
            app.state.grpc = None
            app.state.rabbit_mq = None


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