import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from api import reservations
from settings import get_settings
from services.RabbitMQ import RabbitMQService


settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    rabbitmq = RabbitMQService(settings.rabbitmq_url)
    app.state.rabbitmq = rabbitmq
    consumer_task = None
    try:
        await rabbitmq.setup_reservation_queue()
        consumer_task = asyncio.create_task(rabbitmq.consume_message())
        yield
    finally:
        if consumer_task is not None:
            consumer_task.cancel()
            try:
                await consumer_task
            except asyncio.CancelledError:
                pass
            finally:
                await rabbitmq.close()
                app.state.rabbitmq = None
        else:
            await rabbitmq.close()
            app.state.rabbitmq = None



app = FastAPI(
    title="ReservationService",
    lifespan=lifespan
)

app.include_router(reservations.router)
