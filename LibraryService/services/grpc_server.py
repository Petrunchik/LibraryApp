import grpc
from grpc_server.proto.client_pb2_grpc import LibraryServiceServicer
from grpc_server.proto.client_pb2 import ReservationBookCopyResponse, ReservationResultType
from core.loan_unit_of_work import LoanUnitOfWork


class LibraryServicer(LibraryServiceServicer):
    def __init__(self, session) -> None:
        self.session = session


    async def ReservationCreate(self, request, context):
        async with self.session() as session:
            async with LoanUnitOfWork(session) as uow:
                book_public_id = request.book_public_id

                if not book_public_id:
                    await context.abort(grpc.StatusCode.INVALID_ARGUMENT, "Поле book_public_id обязательно")

                book_copy = await uow.book_copies.reserve_available_copy(book_public_id=book_public_id)
                result = ReservationResultType.RESERVATION_COMPLETED
                if book_copy is None:
                    result = ReservationResultType.RESERVATION_FAILED
                
                return ReservationBookCopyResponse(
                    book_copy_id=str(book_copy.id) if book_copy else None,
                    result=result,
                )