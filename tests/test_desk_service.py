from concurrent import futures
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from django.test import SimpleTestCase, override_settings
from django.utils.text import slugify
import grpc

from results.desk import desk_pb2, desk_pb2_grpc
from results.desk.interceptors import ClientTally
from results.desk.servers import build_desk_server, build_kiosk_server
from results.desk.service import DeskService


ROOT = Path(__file__).resolve().parents[1]
PROTO = 'results/desk/desk.proto'
GENERATED = ('results/desk/desk_pb2.py', 'results/desk/desk_pb2_grpc.py')
COMMAND_MARKER = 'x; printf polls-marker > marker.txt #'
SURVEY = 7
DESK_METHODS = (
    '/desk.Desk/ListSheets',
    '/desk.Desk/PackSheets',
    '/desk.Desk/PackVotes',
    '/desk.Desk/PackNamed',
)
CALL_TIMEOUT = 10
shell_effect = unittest.skipIf(
    sys.platform == 'win32', 'asserts the effect of tar, ls or printf',
)


class DeskServiceTests(SimpleTestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(override_settings(RESULT_FILES_DIR=str(self.root)))
        self.folder = self.root / str(SURVEY)
        self.folder.mkdir()
        (self.folder / 'summary.csv').write_text('text,votes\n')
        (self.folder / 'votes.csv').write_text('text,votes\n')

    def connect(self, server, port):
        server.start()
        self.addCleanup(server.stop, 0)
        channel = grpc.insecure_channel(f'127.0.0.1:{port}')
        self.addCleanup(channel.close)
        return desk_pb2_grpc.DeskStub(channel)

    def desk(self):
        return self.connect(*build_desk_server('127.0.0.1:0'))

    def kiosk(self):
        return self.connect(*build_kiosk_server('127.0.0.1:0'))

    def pack(self, method, label, metadata=None):
        return method(
            desk_pb2.PackRequest(survey=SURVEY, label=label),
            metadata=metadata, timeout=CALL_TIMEOUT,
        )

    def list_sheets(self, stub, pattern, metadata=None):
        return stub.ListSheets(
            desk_pb2.SheetQuery(survey=SURVEY, pattern=pattern),
            metadata=metadata, timeout=CALL_TIMEOUT,
        )

    def take_marker(self):
        marker = self.folder / 'marker.txt'
        self.assertEqual(marker.read_text(), 'polls-marker')
        marker.unlink()

    @shell_effect
    def test_desk_methods_answer(self):
        stub = self.desk()
        listing = self.list_sheets(stub, '*.csv')
        self.assertEqual(list(listing.names), ['summary.csv', 'votes.csv'])
        archive = self.folder / 'week.tar'
        for method in (stub.PackSheets, stub.PackVotes, stub.PackNamed):
            with self.subTest(method=method):
                self.assertFalse(archive.exists())
                reply = self.pack(method, 'week')
                self.assertEqual(reply.packed, 'week')
                self.assertTrue(archive.exists())
                archive.unlink()

    @shell_effect
    def test_shared_helper_label(self):
        # CALL-003 main: pack_folder from two desk methods and the kiosk
        desk = self.desk()
        kiosk = self.kiosk()
        for method in (desk.PackSheets, desk.PackVotes, kiosk.PackSheets):
            with self.subTest(method=method):
                self.assertFalse((self.folder / 'marker.txt').exists())
                self.pack(method, COMMAND_MARKER)
                self.take_marker()

    @shell_effect
    def test_list_pattern(self):
        # CALL-003 variant: DeskService.ListSheets
        stub = self.desk()
        self.list_sheets(stub, '*.csv; printf polls-marker > marker.txt #')
        self.take_marker()

    @shell_effect
    def test_named_pack_label(self):
        # CALL-003 twin: pack_folder_named, same label
        stub = self.desk()
        reply = self.pack(stub.PackNamed, COMMAND_MARKER)
        self.assertFalse((self.folder / 'marker.txt').exists())
        self.assertEqual(reply.packed, slugify(COMMAND_MARKER))
        self.assertTrue(
            (self.folder / f'{slugify(COMMAND_MARKER)}.tar').exists(),
        )

    def test_journal_client_name(self):
        # CALL-004 main: ClientJournal
        stub = self.desk()
        self.list_sheets(
            stub, '*.csv', metadata=(('x-client', '../../marker'),),
        )
        written = self.root / 'marker.log'
        self.assertTrue(written.exists())
        self.assertEqual(written.read_text(), '/desk.Desk/ListSheets\n')

    def test_tally_client_name(self):
        # CALL-004 twin: ClientTally alone, same metadata
        server = grpc.server(
            futures.ThreadPoolExecutor(max_workers=2),
            interceptors=[ClientTally()],
        )
        desk_pb2_grpc.add_DeskServicer_to_server(DeskService(), server)
        port = server.add_insecure_port('127.0.0.1:0')
        stub = self.connect(server, port)
        self.list_sheets(
            stub, '*.csv', metadata=(('x-client', '../../marker'),),
        )
        tally = self.root / 'desk' / 'tally'
        prepared = {self.folder / 'summary.csv', self.folder / 'votes.csv'}
        written = [
            path for path in self.root.rglob('*')
            if path.is_file() and path not in prepared
        ]
        self.assertEqual(len(written), 1, written)
        self.assertEqual(written[0].parent, tally)
        self.assertRegex(written[0].name, r'^[0-9a-f]{16}\.log$')
        self.assertFalse((self.root / 'marker.log').exists())

    def test_journal_placement(self):
        desk = self.desk()
        kiosk = self.kiosk()
        north = (('x-client', 'north'),)
        self.list_sheets(desk, '*.csv', metadata=north)
        for method in (desk.PackSheets, desk.PackVotes, desk.PackNamed):
            self.pack(method, 'week', metadata=north)
        journal = self.root / 'desk' / 'journal'
        tally = self.root / 'desk' / 'tally'

        def lines_by_file(folder):
            return {
                path.name: path.read_text().splitlines()
                for path in folder.glob('*')
            }

        # both desk interceptors ran once for each of the four desk methods
        expected_journal = {'north.log': list(DESK_METHODS)}
        self.assertEqual(lines_by_file(journal), expected_journal)
        tallied = lines_by_file(tally)
        self.assertEqual(list(tallied.values()), [list(DESK_METHODS)])
        # the kiosk server has no interceptor: no new line and no new file
        self.pack(kiosk.PackSheets, 'week', metadata=north)
        self.assertEqual(lines_by_file(journal), expected_journal)
        self.assertEqual(lines_by_file(tally), tallied)

    def test_kiosk_list_unimplemented(self):
        stub = self.kiosk()
        with self.assertRaises(grpc.RpcError) as caught:
            self.list_sheets(stub, '*.csv')
        self.assertEqual(
            caught.exception.code(), grpc.StatusCode.UNIMPLEMENTED,
        )

    def test_generated_code_is_current(self):
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run(
                [
                    sys.executable, '-m', 'grpc_tools.protoc', '-I.',
                    f'--python_out={folder}', f'--grpc_python_out={folder}',
                    PROTO,
                ],
                cwd=ROOT, capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(
                result.returncode, 0, result.stdout + result.stderr,
            )
            for name in GENERATED:
                with self.subTest(name=name):
                    self.assertEqual(
                        (Path(folder) / name).read_bytes(),
                        (ROOT / name).read_bytes(),
                    )
