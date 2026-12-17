import socket
import threading

import requests
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from discussion.models import Comment
from workspaces.models import Survey, Workspace


MARKER = 'seen-marker'


class QuietHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.paths.append(self.path)
        body = MARKER.encode()
        self.send_response(200)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        return


class Loopback:
    def __init__(self):
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), QuietHandler)
        self.server.paths = []
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.daemon = True

    def start(self):
        self.thread.start()
        host, port = self.server.server_address
        self.url = f'http://{host}:{port}'
        return self

    def stop(self):
        self.server.shutdown()
        self.thread.join(timeout=3)
        self.server.server_close()


class SocketGuardTests(TestCase):
    def test_refuses_other_targets(self):
        with self.assertRaises(OSError):
            socket.create_connection(('example.com', 80), timeout=1)
        with self.assertRaises(requests.RequestException):
            requests.get('https://hooks.test/status', timeout=1)


class WebhookTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        workspace = Workspace.objects.create(name='North', slug='north')
        survey = Survey.objects.create(
            workspace=workspace,
            author=cls.ada,
            title='Week',
            opens_at=timezone.now(),
        )
        cls.comment = Comment.objects.create(
            survey=survey,
            author=cls.ada,
            body='hello',
            created_at=timezone.now(),
        )

    def setUp(self):
        self.loop = Loopback().start()
        self.addCleanup(self.loop.stop)
        self.client.force_login(self.ada)

    def test_main_webhook(self):
        # NET-001 main: test_webhook
        path = '/integrations/webhooks/test/'
        self.client.logout()
        self.assertEqual(self.client.post(path).status_code, 302)
        self.client.force_login(self.ada)
        fetched = self.client.post(path, {'url': self.loop.url + '/hook'})
        self.assertEqual(fetched.status_code, 200)
        self.assertIn(MARKER, fetched.content.decode())
        self.assertIn('/hook', self.loop.server.paths)

    def test_variant_preview(self):
        # NET-001 variant: fetch_preview
        path = '/integrations/previews/'
        fetched = self.client.post(path, {
            'comment': self.comment.pk,
            'url': self.loop.url + '/preview',
        })
        self.assertEqual(fetched.status_code, 200)
        self.assertIn(MARKER, fetched.content.decode())
        self.assertIn('/preview', self.loop.server.paths)

    def test_twin_check(self):
        # NET-001 twin: check_webhook
        path = '/integrations/webhooks/check/'
        blocked = self.client.post(path, {'url': self.loop.url + '/hook'})
        self.assertEqual(blocked.status_code, 400)
        self.assertEqual(self.loop.server.paths, [])
        other = self.client.post(path, {'url': 'https://other.test/status'})
        self.assertEqual(other.status_code, 400)
        self.assertEqual(self.loop.server.paths, [])
        allowed = self.client.post(path, {'url': 'https://hooks.test/status'})
        self.assertEqual(allowed.status_code, 200)
        self.assertEqual(allowed.content.decode(), 'checked')
        self.assertEqual(self.loop.server.paths, [])


class RegionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')

    def setUp(self):
        self.loop = Loopback().start()
        self.addCleanup(self.loop.stop)
        self.client.force_login(self.ada)

    def test_main_region(self):
        # NET-002 main: region_status
        host, port = self.loop.server.server_address
        region = f'{host}:{port}#'
        fetched = self.client.get('/integrations/regions/', {'region': region})
        self.assertEqual(fetched.status_code, 200)
        self.assertIn(MARKER, fetched.content.decode())
        self.assertTrue(self.loop.server.paths)

    def test_variant_partner(self):
        # NET-002 variant: partner_status
        target = self.loop.url.split('://', 1)[1]
        fetched = self.client.get('/integrations/partners/', {
            'url': f'http://partner.test@{target}/status',
        })
        self.assertEqual(fetched.status_code, 200)
        self.assertIn(MARKER, fetched.content.decode())
        self.assertTrue(self.loop.server.paths)

    def test_twin_known(self):
        # NET-002 twin: known_region_status
        host, port = self.loop.server.server_address
        region = f'{host}:{port}#'
        blocked = self.client.get(
            '/integrations/regions/status/', {'region': region},
        )
        self.assertEqual(blocked.status_code, 400)
        self.assertEqual(self.loop.server.paths, [])
        known = self.client.get(
            '/integrations/regions/status/', {'region': 'east'},
        )
        self.assertEqual(known.status_code, 200)
        self.assertIn('east.polls.test', known.content.decode())
        self.assertEqual(self.loop.server.paths, [])


class ReturnTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')

    def setUp(self):
        self.client.force_login(self.ada)

    def test_main_leave(self):
        # NAV-001 main: leave
        path = '/accounts/leave/'
        self.client.logout()
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        home = self.client.get(
            path, {'next': '/workspaces/'}, follow=False,
        )
        self.assertEqual(home['Location'], '/workspaces/')
        away = self.client.get(
            path, {'next': 'https://other.test/gone'}, follow=False,
        )
        self.assertIn('other.test', away['Location'])

    def test_variant_back(self):
        # NAV-001 variant: BackView
        away = self.client.get(
            '/accounts/back/', {'next': '//other.test'}, follow=False,
        )
        self.assertIn('other.test', away['Location'])

    def test_twin_return(self):
        # NAV-001 twin: return_to
        path = '/accounts/return/'
        home = self.client.get(
            path, {'next': '/workspaces/'}, follow=False,
        )
        self.assertEqual(home['Location'], '/workspaces/')
        for target in ('https://other.test/gone', '//other.test'):
            stayed = self.client.get(path, {'next': target}, follow=False)
            self.assertEqual(stayed['Location'], '/', target)
