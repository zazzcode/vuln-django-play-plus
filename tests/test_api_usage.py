import base64
import json
from pathlib import Path
import re

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import URLPattern, URLResolver, get_resolver
from django.urls.resolvers import RoutePattern
from rest_framework.views import APIView


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'tests' / 'catalog.json'
FORMAT_SUFFIX_RE = re.compile(r'<drf_format_suffix:format>$')


def bearer_token(user):
    payload = json.dumps({'id': user.pk}).encode()
    return 'Bearer ' + base64.b64encode(payload).decode()


def messages_with(captured, prefix):
    return [
        record.getMessage() for record in captured.records
        if record.getMessage().startswith(prefix)
    ]


def pattern_text(pattern):
    if isinstance(pattern, RoutePattern):
        return FORMAT_SUFFIX_RE.sub('', str(pattern))
    return pattern.regex.pattern.lstrip('^').rstrip('$')


def view_class(callback):
    return getattr(callback, 'cls', None) or getattr(
        callback, 'view_class', None,
    )


def framework_routes(patterns, prefix='/'):
    routes = set()
    for entry in patterns:
        path = prefix + pattern_text(entry.pattern)
        if isinstance(entry, URLResolver):
            routes |= framework_routes(entry.url_patterns, path)
        elif isinstance(entry, URLPattern):
            cls = view_class(entry.callback)
            if isinstance(cls, type) and issubclass(cls, APIView):
                routes.add(path)
    return routes


class UsageLogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')

    def fetch_me(self):
        token = bearer_token(self.ada)
        with self.assertLogs('api.usage', level='INFO') as captured:
            response = self.client.get('/api/me/', HTTP_AUTHORIZATION=token)
        return token, response, captured

    def test_client_line(self):
        # CALL-005 main: ClientUsage
        token, response, captured = self.fetch_me()
        self.assertEqual(response.status_code, 200)
        client_lines = messages_with(captured, 'client ')
        self.assertTrue(client_lines)
        self.assertTrue(any(token in line for line in client_lines))

    def test_route_line(self):
        # CALL-005 twin: RouteUsage, same header
        token, response, captured = self.fetch_me()
        self.assertEqual(response.status_code, 200)
        usage_lines = messages_with(captured, 'usage ')
        self.assertEqual(len(usage_lines), 1)
        self.assertIn('GET /api/me/', usage_lines[0])
        self.assertIn(str(len(token)), usage_lines[0])
        self.assertNotIn(token.split(' ', 1)[1], usage_lines[0])

    def test_entries_are_framework_views(self):
        expected = framework_routes(get_resolver().url_patterns)
        rows = [
            row for row in json.loads(CATALOG.read_text(encoding='utf-8'))
            if row['id'] == 'CALL-005'
        ]
        self.assertEqual(len(rows), 2)
        for row in rows:
            with self.subTest(role=row['role']):
                self.assertEqual(set(row['entries']), expected)
                self.assertEqual(len(row['entries']), len(expected))
