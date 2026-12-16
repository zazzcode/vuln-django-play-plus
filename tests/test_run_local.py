import contextlib
import html
import os
from pathlib import Path
import re
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request

import psutil


ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / 'scripts' / 'run_local.py'
TITLES = (
    'Which season do you prefer?',
    'Which drink would you like?',
    'Which fruit would you choose?',
    'Where would you take a walk?',
    'Which pet would you choose?',
)


def free_port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


def fetch(url, data=None, opener=None):
    if opener is None:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(url, data=data, timeout=2) as response:
        return response.read().decode()


class LauncherTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.parent = Path(temporary.name) / ('lab-' + 'long' * 25)
        self.parent.mkdir()
        self.keep = self.parent / 'keep.txt'
        self.keep.write_text('preserve me')
        self.env = dict(
            os.environ,
            PATH=os.defpath,
            SQL_ENGINE='invalid',
            SQL_DATABASE='invalid',
            SQL_HOST='invalid',
            PGHOSTADDR='127.0.0.1',
            PGPORT='1',
        )
        self.env.pop('DJANGO_SUPERUSER_USERNAME', None)

    def command(self, *args, sqlite=False):
        options = ['--sqlite'] if sqlite else []
        return [
            sys.executable, str(LAUNCHER), *options,
            '--data-root', str(self.parent), *args,
        ]

    def assert_clean(self):
        self.assertEqual(list(self.parent.iterdir()), [self.keep])
        self.assertEqual(self.keep.read_text(), 'preserve me')

    @contextlib.contextmanager
    def serve(self, *args, sqlite=False, stop_signal=signal.SIGTERM):
        port = free_port()
        url = f'http://127.0.0.1:{port}'
        command = self.command('serve', '--port', str(port), *args,
                               sqlite=sqlite)
        with tempfile.TemporaryFile(mode='w+') as log:
            child = subprocess.Popen(
                command, cwd=ROOT, env=self.env,
                stdout=log, stderr=subprocess.STDOUT, start_new_session=True,
            )
            try:
                deadline = time.monotonic() + 60
                while child.poll() is None and time.monotonic() < deadline:
                    try:
                        page = fetch(url + '/polls/')
                    except urllib.error.URLError:
                        time.sleep(0.1)
                    else:
                        break
                else:
                    log.seek(0)
                    self.fail(f'Launcher did not start:\n{log.read()}')

                yield url, page, child
            finally:
                stopped = child.poll() is None
                if stopped:
                    if stop_signal == signal.SIGINT:
                        os.killpg(child.pid, stop_signal)
                    else:
                        child.send_signal(stop_signal)
                try:
                    child.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid, signal.SIGKILL)
                    child.wait(timeout=5)
                    log.seek(0)
                    self.fail(f'Launcher did not stop:\n{log.read()}')
                if stopped:
                    log.seek(0)
                    self.assertEqual(child.returncode, 128 + stop_signal,
                                     log.read())

    def assert_seeded(self, url, page):
        for title in TITLES:
            self.assertIn(title, page)
        link = re.search(r'href="([^"]+)">The SQL Injector Page</a>', page)
        self.assertIsNotNone(link)
        data = fetch(url + html.unescape(link[1]))
        for title in TITLES:
            self.assertIn(title, data)

    def assert_exited(self, processes):
        for process in processes:
            try:
                alive = process.is_running() and (
                    process.status() != psutil.STATUS_ZOMBIE
                )
            except psutil.NoSuchProcess:
                alive = False
            self.assertFalse(alive, f'Process {process.pid} still running')

    def private_socket(self, pidfile):
        socket_dir = Path(pidfile.read_text().splitlines()[4])
        self.assertTrue(socket_dir.is_absolute())
        self.assertEqual(socket_dir.stat().st_mode & 0o077, 0)
        return socket_dir

    @unittest.skipUnless(os.name == 'posix', 'POSIX shutdown signals')
    def test_postgres_serve_isolation_restart_and_shutdown(self):
        with self.serve(stop_signal=signal.SIGINT) as (url, page, first):
            self.assert_seeded(url, page)
            self.assertIn('Spring - 0 votes', fetch(url + '/polls/1/results/'))
            pidfile, = self.parent.rglob('postmaster.pid')
            first_socket = self.private_socket(pidfile)
            pid = int(pidfile.read_text().splitlines()[0])
            first_processes = [
                psutil.Process(pid), *psutil.Process(first.pid).children(),
            ]
            with self.serve('--gunicorn') as (other, other_page, second):
                self.assert_seeded(other, other_page)
                second_pidfile, = set(self.parent.rglob('postmaster.pid')) - {
                    pidfile,
                }
                second_pid = int(second_pidfile.read_text().splitlines()[0])
                second_socket = self.private_socket(second_pidfile)
                self.assertNotEqual(first_socket, second_socket)
                second_processes = [
                    psutil.Process(second_pid),
                    *psutil.Process(second.pid).children(recursive=True),
                ]
                self.assertNotEqual(pid, second_pid)
                vote = urllib.parse.urlencode({'choice': 1}).encode()
                self.assertIn('Spring - 1 vote',
                              fetch(url + '/polls/1/vote/', vote))
                self.assertIn('Spring - 0 votes',
                              fetch(other + '/polls/1/results/'))
            self.assert_exited(second_processes)
            self.assertFalse(second_pidfile.parent.exists())
            self.assertFalse(second_socket.exists())
        self.assert_exited(first_processes)
        self.assertFalse(first_socket.exists())
        self.assert_clean()

        with self.serve() as (url, page, _):
            self.assert_seeded(url, page)
            self.assertIn('Spring - 0 votes', fetch(url + '/polls/1/results/'))
        self.assert_clean()

    @unittest.skipUnless(os.name == 'posix', 'POSIX shutdown signals')
    def test_configured_admin_can_browse_demo_surveys(self):
        self.env.update(
            DJANGO_SUPERUSER_USERNAME='organizer',
            DJANGO_SUPERUSER_PASSWORD='samplepassword',
            DJANGO_SUPERUSER_EMAIL='organizer@example.com',
        )
        with self.serve('--create-superuser', sqlite=True) as (url, _, _):
            opener = urllib.request.build_opener(
                urllib.request.ProxyHandler({}),
                urllib.request.HTTPCookieProcessor(),
            )
            login = url + '/admin/login/'
            form = fetch(login, opener=opener)
            token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"',
                              form)
            self.assertIsNotNone(token)
            data = urllib.parse.urlencode({
                'csrfmiddlewaretoken': token[1],
                'username': 'organizer',
                'password': 'samplepassword',
                'next': '/admin/workspaces/survey/',
            }).encode()
            surveys = fetch(login, data, opener)
            self.assertIn('6 surveys', surveys.splitlines())
            self.assertIn('Community garden', surveys)
            self.assertIn('Weekend market', surveys)
            users = fetch(url + '/admin/auth/user/?is_superuser__exact=1',
                          opener=opener)
            self.assertIn('1 user', users.splitlines())
            self.assertIn('>organizer</a>', users)
        self.assert_clean()

    @unittest.skipUnless(os.name == 'posix', 'POSIX shutdown signals')
    def test_sqlite_serves_seeded_data_and_cleans_up(self):
        with self.serve(sqlite=True) as (url, page, child):
            self.assert_seeded(url, page)
            processes = psutil.Process(child.pid).children(recursive=True)
            self.assertTrue(processes)
        self.assert_exited(processes)
        self.assert_clean()

    @unittest.skipUnless(os.name == 'posix', 'POSIX shutdown signals')
    def test_interrupt_during_postgres_startup(self):
        command = self.command('serve', '--port', str(free_port()))
        with tempfile.TemporaryFile(mode='w+') as log:
            with subprocess.Popen(
                command, cwd=ROOT, env=self.env, stdout=log,
                stderr=subprocess.STDOUT, start_new_session=True,
            ) as child:
                try:
                    deadline = time.monotonic() + 10
                    while child.poll() is None and time.monotonic() < deadline:
                        if psutil.Process(child.pid).children():
                            break
                        time.sleep(0.005)
                    else:
                        log.seek(0)
                        self.fail('No Postgres setup process:\n' + log.read())
                    os.killpg(child.pid, signal.SIGINT)
                    status = child.wait(timeout=15)
                    log.seek(0)
                    self.assertEqual(status, 130, log.read())
                finally:
                    if child.poll() is None:
                        child.terminate()
                        try:
                            child.wait(timeout=15)
                        except subprocess.TimeoutExpired:
                            os.killpg(child.pid, signal.SIGKILL)
                            child.wait(timeout=5)
        self.assert_clean()

    def run_launcher(self, *args, sqlite=False):
        return subprocess.run(
            self.command(*args, sqlite=sqlite),
            cwd=ROOT, env=self.env, capture_output=True, text=True,
            timeout=60,
        )

    def test_postgres_leaves_shared_temp_directory_untouched(self):
        shared = self.parent.parent / 'shared'
        shared.mkdir(mode=0o700)
        self.env.update(dict.fromkeys(
            ('TEMP', 'TMP', 'TMPDIR', 'HOME', 'XDG_RUNTIME_DIR'), str(shared),
        ))
        result = self.run_launcher('manage', 'check')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(list(shared.iterdir()), [])
        self.assert_clean()

    def test_forwarded_commands_and_failed_manage_cleanup(self):
        for sqlite in (False, True):
            with self.subTest(sqlite=sqlite):
                result = self.run_launcher(
                    'test', 'polls.tests.SeedPollsTests',
                    '--verbosity', '0', sqlite=sqlite,
                )
                self.assertEqual(
                    result.returncode, 0, result.stdout + result.stderr,
                )
                self.assertIn('Ran 1 test', result.stderr)
                self.assert_clean()

                result = self.run_launcher(
                    'manage', 'shell', '-c',
                    'from polls.models import Question; '
                    'from workspaces.models import Survey; '
                    'from django.contrib.auth.models import User; '
                    'print(Question.objects.count(), Survey.objects.count(), '
                    'User.objects.get(is_superuser=True).username)',
                    sqlite=sqlite,
                )
                self.assertEqual(
                    result.returncode, 0, result.stdout + result.stderr,
                )
                self.assertEqual(result.stdout.splitlines()[-1], '5 6 admin')
                self.assert_clean()

        result = self.run_launcher('manage', 'missing_command')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Unknown command', result.stderr)
        self.assert_clean()

    def test_rejects_server_command_and_invalid_port(self):
        for command in ('runserver', 'testserver'):
            with self.subTest(command=command):
                result = self.run_launcher(
                    'manage', command, '--help', sqlite=True,
                )
                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertIn('use serve', result.stderr)
                self.assertEqual(result.stdout, '')
        result = self.run_launcher('serve', '--port', '65536')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('port must be between', result.stderr)
        self.assert_clean()
