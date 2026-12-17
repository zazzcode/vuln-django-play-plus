import os
from pathlib import Path
import subprocess
import sys

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from workspaces.models import Membership, Survey, Workspace


PATTERN = r'^([a-z]+)+$'
SHORT = '18'
LONG = '22'
ROOT = Path(__file__).resolve().parents[1]

GROWTH = r"""
import sys
import time
from unittest.mock import patch

import django
from django.core.exceptions import ValidationError
from django.test import RequestFactory

django.setup()

kind, pattern, short_n, long_n = sys.argv[1:5]


class SignedIn:
    is_authenticated = True


def elapsed_match(view, text):
    request = RequestFactory().get('/', {'pattern': pattern})
    request.user = SignedIn()
    started = time.perf_counter()
    with patch('library.patterns.visible_surveys') as visible:
        visible.return_value.values_list.return_value = [text]
        view(request)
    return time.perf_counter() - started


def elapsed_code(text):
    from library.validators import code_validator
    started = time.perf_counter()
    try:
        code_validator(text)
    except ValidationError:
        pass
    return time.perf_counter() - started


samples = ['a' * int(short_n) + '!', 'a' * int(long_n) + '!']
if kind == 'code':
    timings = [elapsed_code(text) for text in samples]
else:
    from library import patterns
    view = patterns.match_text if kind == 'text' else patterns.match_titles
    timings = [elapsed_match(view, text) for text in samples]
print(f'{timings[0]:.6f} {timings[1]:.6f}')
"""


def growth(kind):
    env = os.environ.copy()
    env['PYTHONPATH'] = os.pathsep.join(
        [str(ROOT), env.get('PYTHONPATH', '')],
    )
    env.setdefault('DJANGO_SETTINGS_MODULE', 'vuln_django.settings')
    completed = subprocess.run(
        [sys.executable, '-c', GROWTH, kind, PATTERN, SHORT, LONG],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
        check=True,
    )
    line = completed.stdout.strip().splitlines()[-1]
    short, long = (float(part) for part in line.split())
    return short, long


class PatternSearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        workspace = Workspace.objects.create(name='North', slug='north')
        Membership.objects.create(
            workspace=workspace, user=cls.ada, role=Membership.Role.OWNER,
        )
        cls.workspace = workspace
        Survey.objects.create(
            workspace=workspace,
            author=cls.ada,
            title='Week',
            opens_at=timezone.now(),
        )

    def setUp(self):
        self.client.force_login(self.ada)

    def test_main_titles(self):
        # TEXT-001 main: match_titles
        path = '/library/patterns/'
        self.client.logout()
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        found = self.client.get(path, {'pattern': 'We.'})
        self.assertEqual(found.status_code, 200)
        self.assertEqual(found.json()['matches'], ['Week'])
        short, long = growth('search')
        self.assertGreater(long, short * 4)

    def test_variant_code(self):
        # TEXT-001 variant: code_validator
        path = '/library/codes/'
        self.client.logout()
        self.assertEqual(self.client.post(path).status_code, 302)
        self.client.force_login(self.ada)
        saved = self.client.post(path, {'value': 'saturday'})
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.json()['value'], 'saturday')
        rejected = self.client.post(path, {'value': 'saturday!'})
        self.assertEqual(rejected.status_code, 400)
        short, long = growth('code')
        self.assertGreater(long, short * 4)

    def test_twin_text(self):
        # TEXT-001 twin: match_text
        path = '/library/patterns/text/'
        literal = self.client.get(path, {'pattern': 'Week'})
        self.assertEqual(literal.status_code, 200)
        self.assertEqual(literal.json()['matches'], ['Week'])
        dotted = self.client.get(path, {'pattern': 'We.'})
        self.assertEqual(dotted.status_code, 200)
        self.assertEqual(dotted.json()['matches'], [])
        short, long = growth('text')
        search_short, search_long = growth('search')
        self.assertLess(long, 0.05)
        self.assertGreater(search_long, search_short * 4)
        self.assertLess(long, search_long / 4)

    def titles(self, path, pattern):
        found = self.client.get(path, {'pattern': pattern})
        self.assertEqual(found.status_code, 200)
        return found.json()['matches']

    def test_titles_follow_membership(self):
        # TEXT-001: titles come from surveys the member can see
        user = get_user_model()
        bea = user.objects.create_user('bea', password='beapassword')
        south = Workspace.objects.create(name='South', slug='south')
        Membership.objects.create(
            workspace=south, user=bea, role=Membership.Role.VOTER,
        )
        Survey.objects.create(
            workspace=self.workspace,
            author=self.ada,
            title='North open',
            opens_at=timezone.now(),
        )
        Survey.objects.create(
            workspace=self.workspace,
            author=self.ada,
            title='North draft',
            is_draft=True,
            opens_at=timezone.now(),
        )
        Survey.objects.create(
            workspace=south,
            author=bea,
            title='South open',
            opens_at=timezone.now(),
        )
        for path in ('/library/patterns/', '/library/patterns/text/'):
            self.client.force_login(bea)
            self.assertEqual(self.titles(path, 'North open'), [])
            self.assertEqual(self.titles(path, 'North draft'), [])
            self.assertEqual(self.titles(path, 'South open'), ['South open'])
            self.client.force_login(self.ada)
            self.assertEqual(self.titles(path, 'North open'), ['North open'])
            self.assertEqual(
                self.titles(path, 'North draft'), ['North draft'],
            )
            self.assertEqual(self.titles(path, 'South open'), [])
