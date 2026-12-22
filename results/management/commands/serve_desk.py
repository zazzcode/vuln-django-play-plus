from django.core.management.base import BaseCommand

from results.desk.servers import build_desk_server, build_kiosk_server


class Command(BaseCommand):
    help = 'Serve the results desk and the kiosk over gRPC.'

    def add_arguments(self, parser):
        parser.add_argument('--desk-port', type=int, default=50061)
        parser.add_argument('--kiosk-port', type=int, default=50062)

    def handle(self, *args, **options):
        desk, desk_port = build_desk_server(
            f"127.0.0.1:{options['desk_port']}",
        )
        kiosk, kiosk_port = build_kiosk_server(
            f"127.0.0.1:{options['kiosk_port']}",
        )
        desk.start()
        kiosk.start()
        self.stdout.write(
            f'desk 127.0.0.1:{desk_port} kiosk 127.0.0.1:{kiosk_port}',
        )
        self.stdout.flush()
        desk.wait_for_termination()
