import grpc
from integrations.library_grpc.client_pb2 import ReservationBookCopyRequest
from integrations.library_grpc.client_pb2_grpc import LibraryServiceStub
from settings import get_settings


class LibraryGRCPClient:
    def __init__(self) -> None:
        self.address = get_settings().grpc_address
        self.channel = grpc.aio.insecure_channel(self.address)
        self.stub = LibraryServiceStub(self.channel)


    async def reserve_book_copy(self, book_public_id: str):
        return await self.stub.ReservationCreate(
            ReservationBookCopyRequest(book_public_id=book_public_id),
            timeout=3,
        )


    async def close(self) -> None:
        await self.channel.close()