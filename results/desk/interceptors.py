import hashlib
import os

import grpc
from django.conf import settings


def journal_folder(kind):
    folder = os.path.join(settings.RESULT_FILES_DIR, 'desk', kind)
    os.makedirs(folder, exist_ok=True)
    return folder


class ClientJournal(grpc.ServerInterceptor):
    def intercept_service(self, continuation, handler_call_details):
        metadata = dict(handler_call_details.invocation_metadata)
        client = metadata.get('x-client', 'unknown')
        path = os.path.join(journal_folder('journal'), f'{client}.log')
        with open(path, 'a', encoding='utf-8') as journal:
            journal.write(f'{handler_call_details.method}\n')
        return continuation(handler_call_details)


class ClientTally(grpc.ServerInterceptor):
    def intercept_service(self, continuation, handler_call_details):
        metadata = dict(handler_call_details.invocation_metadata)
        client = metadata.get('x-client', 'unknown')
        digest = hashlib.sha256(client.encode()).hexdigest()[:16]
        path = os.path.join(journal_folder('tally'), f'{digest}.log')
        with open(path, 'a', encoding='utf-8') as tally:
            tally.write(f'{handler_call_details.method}\n')
        return continuation(handler_call_details)
