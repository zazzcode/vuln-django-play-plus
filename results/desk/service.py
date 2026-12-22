import subprocess
from pathlib import Path

from django.conf import settings

from . import desk_pb2, desk_pb2_grpc
from .bundles import pack_folder, pack_folder_named


def folder_for(survey):
    folder = Path(settings.RESULT_FILES_DIR) / str(survey)
    folder.mkdir(parents=True, exist_ok=True)
    return folder


class DeskService(desk_pb2_grpc.DeskServicer):
    def ListSheets(self, request, context):
        listing = subprocess.run(
            f'ls {request.pattern}', shell=True,
            cwd=folder_for(request.survey),
            capture_output=True, text=True, timeout=30,
        )
        return desk_pb2.SheetList(names=listing.stdout.split())

    def PackSheets(self, request, context):
        folder = folder_for(request.survey)
        packed = pack_folder(folder, request.label, '*.csv')
        return desk_pb2.PackReply(packed=packed)

    def PackVotes(self, request, context):
        folder = folder_for(request.survey)
        packed = pack_folder(folder, request.label, 'votes*.csv')
        return desk_pb2.PackReply(packed=packed)

    def PackNamed(self, request, context):
        folder = folder_for(request.survey)
        packed = pack_folder_named(folder, request.label, '*.csv')
        return desk_pb2.PackReply(packed=packed)


class KioskService(desk_pb2_grpc.DeskServicer):
    def PackSheets(self, request, context):
        folder = folder_for(request.survey)
        packed = pack_folder(folder, request.label, 'summary*.csv')
        return desk_pb2.PackReply(packed=packed)
