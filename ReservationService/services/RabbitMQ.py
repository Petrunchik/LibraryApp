import asyncio, logging

import aio_pika, aio_pika.abc
from pydantic import ValidationError

from core.database import async_session_maker
from schemas.events import DefaultMessage, BookCopyEventPayload
from services.reservations import ReservationService, WaitingReaderNotFound, BookCopyUnavailable, ReservationNotFound
from repositories.reservations import ReservationRepository
from repositories.reservations_history import ReservationHistoryRespository

class RabbitMQService:
    def __init__(self, url: str) -> None:
        self.url = url
        self.connection: aio_pika.abc.AbstractRobustConnection | None = None
        self.channel: aio_pika.abc.AbstractChannel | None = None
        self.queue: aio_pika.abc.AbstractQueue | None = None
        self._lock = asyncio.Lock()


    async def connect(self) -> aio_pika.abc.AbstractChannel:
        async with self._lock:
            if self.connection is None:
                self.connection = await aio_pika.connect_robust(self.url)
                self.channel = None
            if self.channel is None:
                self.channel = await self.connection.channel()
            return self.channel


    async def setup_reservation_queue(self, durable: bool = True) -> None:
        channel = await self.connect()

        exchange = await channel.declare_exchange(
            "library.events",
            aio_pika.ExchangeType.TOPIC,
            durable=True,
        )

        queue = await channel.declare_queue("reservation-service.events", durable=durable)
        for routing_key in (
            "book_copy.available",
            "book_copy.added"
        ):
            await queue.bind(exchange, routing_key)
        self.queue = queue


    async def handle_book_copy_event(self, message: aio_pika.abc.AbstractIncomingMessage) -> None:
        event = DefaultMessage[BookCopyEventPayload].model_validate_json(message.body)
        async with async_session_maker() as session:
            service = ReservationService(
                reservation_repo=ReservationRepository(db=session), 
                reservation_history_repo=ReservationHistoryRespository(db=session)
            )
            await service.asign_available_copy(event.payload.book_public_id)


    async def publish_message(self, message: DefaultMessage, routing_key: str) -> None:
        channel = await self.connect()

        exchange = await channel.declare_exchange("library.events", aio_pika.ExchangeType.TOPIC, durable=True)

        logging.warning(f"message: {message.model_dump_json().encode()}, routing_key: {routing_key}")
        
        await exchange.publish(
            aio_pika.Message(
                body=message.model_dump_json().encode(),
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT
            ),
            routing_key=routing_key # ключ маршрутизации
        )
        logging.info(f"RabbitMQ: Сообщение опубликовано: {message}")


    async def consume_message(self) -> None:
        if self.queue is None:
            raise Exception("Очередь не объявлена")
        async with self.queue.iterator() as queue_iter:
            async for message in queue_iter:
                try:
                    if message.routing_key in ("book_copy.available", "book_copy.added"):
                        logging.warning("Событие передается в handle_book_copy_event")
                        await self.handle_book_copy_event(message)
                    else:
                        logging.warning(f"Неизвестный routong-key: {message.routing_key}")
                except (BookCopyUnavailable, WaitingReaderNotFound, ReservationNotFound):
                    logging.warning("Событие обработано: назначать сейчас нечего")
                    await message.ack()
                except ValidationError:
                    logging.exception("Некорректное событие")
                    await message.reject()
                except Exception as ex:
                    logging.exception(f"Неизвестная ошибка: {ex}")
                    await message.nack(requeue=True)
                else:
                    await message.ack()


    async def close(self) -> None:
        if self.connection is not None:
            await self.connection.close()
        self.connection = None
        self.channel = None