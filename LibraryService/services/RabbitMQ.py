import asyncio, logging

import aio_pika, aio_pika.abc

from schemas.events import DefaultMessage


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


    async def close(self) -> None:
        if self.connection is not None:
            await self.connection.close()
        self.connection = None
        self.channel = None