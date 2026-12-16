#!/usr/bin/env python3
"""Run the polls app with a database that lasts for one invocation."""

import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]


class DatabaseStartupError(RuntimeError):
    pass


def port_number(value):
    port = int(value)
    if not 1 <= port <= 65535:
        raise argparse.ArgumentTypeError('port must be between 1 and 65535')
    return port


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sqlite', action='store_true')
    parser.add_argument('--data-root', type=Path)
    commands = parser.add_subparsers(dest='command')
    serve = commands.add_parser('serve', help='serve on 127.0.0.1')
    serve.add_argument('--port', type=port_number, default=8020)
    serve.add_argument('--gunicorn', action='store_true')
    serve.add_argument('--create-superuser', action='store_true')
    test = commands.add_parser('test', help='run the Django tests')
    test.add_argument('arguments', nargs=argparse.REMAINDER)
    manage = commands.add_parser('manage', help='run a management command')
    manage.add_argument('arguments', nargs=argparse.REMAINDER)
    parser.set_defaults(port=8020, gunicorn=False, create_superuser=False)
    # Django owns the arguments after test or manage.
    for index, arg in enumerate(sys.argv[1:], start=1):
        if arg in ('test', 'manage') and (
            sys.argv[index - 1] != '--data-root'
        ):
            options = parser.parse_args(sys.argv[1:index + 1])
            options.arguments = sys.argv[index + 1:]
            break
    else:
        options = parser.parse_args()
    if options.command == 'manage':
        if not options.arguments or options.arguments[0].startswith('-'):
            parser.error('manage requires a Django management command')
        if options.arguments[0] in ('runserver', 'testserver'):
            parser.error('use serve to start the local web server')
    if options.data_root is not None and not options.data_root.is_dir():
        parser.error('--data-root must be an existing directory')
    if not options.sqlite and os.name == 'posix' and os.geteuid() == 0:
        parser.error('run Postgres as an unprivileged user or use --sqlite')
    return options


@contextmanager
def database_env(data, sqlite):
    env = {
        key: value for key, value in os.environ.items()
        if not key.upper().startswith(('SQL_', 'PG'))
        and key.upper() != 'GUNICORN_CMD_ARGS'
    }
    if sqlite:
        env.update(
            SQL_ENGINE='django.db.backends.sqlite3',
            SQL_DATABASE=str(data / 'db.sqlite3'),
        )
        yield env
        return

    from fasteners import InterProcessLock
    from pixeltable_pgserver import get_server
    from psycopg.conninfo import conninfo_to_dict

    # pg_ctl builds a shell command containing the cluster and socket paths.
    if os.name == 'posix' and not re.fullmatch(r'[A-Za-z0-9_./-]+', str(data)):
        raise ValueError('Postgres data directory path uses unsupported '
                         'characters. Choose a different --data-root.')
    with tempfile.TemporaryDirectory(
        prefix='polls-socket-', dir='/tmp' if os.name == 'posix' else None,
    ) as runtime:
        server = get_server(
            data, cleanup_mode='delete', start=False, postgres_version=16,
        )
        # pgserver 0.7.2 creates its shared lock at import time, before
        # the instance has a private socket directory.
        server.runtime_path = Path(runtime)
        server.lock_path = server.runtime_path / '.lockfile'
        server._lock = InterProcessLock(server.lock_path)
        previous_umask = os.umask(0o077)
        try:
            server.start()
        except BaseException as exc:
            if (data / 'postmaster.pid').exists():
                subprocess.run(
                    [str(server.bin_path / ('pg_ctl.exe' if os.name == 'nt'
                                            else 'pg_ctl')),
                     '-w', '-D', str(data), 'stop'],
                    check=True, start_new_session=os.name == 'posix',
                )
            if isinstance(exc, subprocess.SubprocessError):
                raise DatabaseStartupError(str(exc)) from exc
            raise
        finally:
            os.umask(previous_umask)
        try:
            info = conninfo_to_dict(server.get_uri())
            db_port = info.get('port') or server.get_postmaster_info().port
            env.update(
                SQL_ENGINE='django.db.backends.postgresql',
                SQL_DATABASE=info['dbname'],
                SQL_HOST=info['host'],
                SQL_USER=info['user'],
                SQL_PORT=str(db_port),
                SQL_PASSWORD=info.get('password', ''),
            )
            yield env
        finally:
            server.cleanup()


def commands(options):
    manage = [sys.executable, str(ROOT / 'manage.py')]
    if options.command == 'test':
        yield [*manage, 'test', *options.arguments]
        return
    yield [*manage, 'migrate', '--noinput']
    if options.create_superuser:
        yield [*manage, 'createsuperuser', '--noinput']
    yield [*manage, 'load_demo', '--force']
    if options.command == 'manage':
        yield [*manage, *options.arguments]
        return
    address = f'127.0.0.1:{options.port}'
    if options.gunicorn:
        yield [
            sys.executable, '-m', 'gunicorn', '--bind', address, '--workers',
            '2', 'vuln_django.wsgi:application',
        ]
    else:
        yield [*manage, 'runserver', address, '--noreload', '--insecure']


def stop_child(child):
    if child.poll() is not None:
        return
    if os.name == 'posix':
        try:
            os.killpg(child.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    else:
        child.terminate()
    try:
        child.wait(timeout=8)
    except subprocess.TimeoutExpired:
        if os.name == 'posix':
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        else:
            child.kill()
        child.wait(timeout=5)


def run(options):
    interrupted = None

    def on_signal(signum, _frame):
        nonlocal interrupted
        if interrupted is None:
            interrupted = signum

    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, on_signal)

    try:
        with (
            tempfile.TemporaryDirectory(
                prefix='polls-lab-', dir=options.data_root,
            ) as folder,
            database_env(Path(folder).resolve(), options.sqlite) as env,
        ):
            for command in commands(options):
                if interrupted is not None:
                    break
                child = subprocess.Popen(
                    command, cwd=ROOT, env=env,
                    start_new_session=os.name == 'posix',
                )
                try:
                    status = 0
                    while interrupted is None:
                        try:
                            status = child.wait(timeout=0.1)
                        except subprocess.TimeoutExpired:
                            continue
                        break
                    if status and interrupted is None:
                        return 128 - status if status < 0 else status
                finally:
                    stop_child(child)
    except DatabaseStartupError:
        if interrupted is None:
            raise
    return 128 + interrupted if interrupted is not None else 0


def main():
    options = parse_args()
    try:
        return run(options)
    except (DatabaseStartupError, OSError, ValueError,
            subprocess.SubprocessError) as exc:
        print(f'run_local: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
