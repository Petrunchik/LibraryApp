import grpc
from .proto.client_pb2_grpc import add_LibraryServiceServicer_to_server
from settings import get_settings
from services.grpc_server import LibraryServicer
from core.database import async_session_maker

class GRPCServer:
    def __init__(self) -> None:
        self.server = grpc.aio.server()
        self.address = get_settings().grpc_address


    async def connect(self) -> None:
        servicer = LibraryServicer(session=async_session_maker)
        add_LibraryServiceServicer_to_server(servicer, self.server)
        if not self.address:
            raise ValueError("Адрес сервера не задан")
        port = self.server.add_insecure_port(self.address)
        if port == 0:
            raise RuntimeError(f"Не удалось привязать gRPC-сервер к адресу {self.address}")


    async def run(self) -> None:
        await self.server.start()


    async def stop(self) -> None:
        if self.server:
            await self.server.stop(grace=5)