from concurrent import futures

import grpc

from . import desk_pb2_grpc
from .interceptors import ClientJournal, ClientTally
from .service import DeskService, KioskService


def build_desk_server(address):
    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=4),
        interceptors=[ClientJournal(), ClientTally()],
    )
    desk_pb2_grpc.add_DeskServicer_to_server(DeskService(), server)
    port = server.add_insecure_port(address)
    return server, port


def build_kiosk_server(address):
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=2))
    desk_pb2_grpc.add_DeskServicer_to_server(KioskService(), server)
    port = server.add_insecure_port(address)
    return server, port
