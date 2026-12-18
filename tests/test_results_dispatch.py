import sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
import tempfile

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.utils.text import slugify

from workspaces.models import Membership, Option, Survey, Workspace


SAMPLE_TIME = datetime(2020, 1, 2, 12, tzinfo=timezone.utc)
COMMAND_MARKER = 'x; printf polls-marker > marker.txt #'
MARKUP_MARKER = '<b id="polls-marker">m</b>'
ADDRESS_MARKER = 'https://other.test/'
WIDE_LAYOUT = 'wide layout\n'
NARROW_LAYOUT = 'narrow layout\n'
MARKER_TXT = 'parent-marker\n'


class TagFinder(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = set()

    def handle_starttag(self, tag, attrs):
        self.tags.add((tag, dict(attrs).get('id')))


def marked(response):
    finder = TagFinder()
    finder.feed(body(response))
    return ('b', 'polls-marker') in finder.tags


def body(response):
    if response.streaming:
        return b''.join(response.streaming_content).decode()
    return response.content.decode()


class DispatchCaseFixture(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.ben = user.objects.create_user('ben', password='benpassword')
        north = Workspace.objects.create(name='North', slug='north')
        south = Workspace.objects.create(name='South', slug='south')
        Membership.objects.create(
            workspace=north, user=cls.ada, role=Membership.Role.OWNER,
        )
        Membership.objects.create(
            workspace=south, user=cls.ben, role=Membership.Role.OWNER,
        )
        cls.survey = Survey.objects.create(
            workspace=north, author=cls.ada, title='Week',
            opens_at=SAMPLE_TIME,
        )
        Option.objects.create(
            survey=cls.survey, text='Milk', votes=30, position=5,
        )
        Option.objects.create(
            survey=cls.survey, text='Tea', votes=10, position=9,
        )

    def setUp(self):
        self.client.force_login(self.ada)

    def temp_root(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(override_settings(RESULT_FILES_DIR=str(root)))
        return root


class ExportFormatTests(DispatchCaseFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/export/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/export/note/'

    def setUp(self):
        if sys.platform == 'win32':
            self.skipTest('the export pages run printf')
        super().setUp()
        self.root = self.temp_root()
        self.folder = self.root / str(self.survey.pk)

    def post(self, url, kind):
        return self.client.post(
            url, {'format': kind, 'label': COMMAND_MARKER},
        )

    def test_text_format(self):
        # CMD-005: format=text
        main = self.post(self.main_url(), 'text')
        self.assertEqual(main.status_code, 200)
        self.assertEqual(
            (self.folder / 'marker.txt').read_text(), 'polls-marker',
        )
        (self.folder / 'marker.txt').unlink()
        twin = self.post(self.twin_url(), 'text')
        self.assertEqual(twin.status_code, 200)
        self.assertFalse((self.folder / 'marker.txt').exists())
        self.assertIn(
            COMMAND_MARKER, (self.folder / 'results.txt').read_text(),
        )

    def test_csv_format(self):
        # CMD-005: format=csv
        name = f'{slugify(COMMAND_MARKER)}.csv'
        main = self.post(self.main_url(), 'csv')
        self.assertEqual(main.status_code, 200)
        self.assertFalse((self.folder / 'marker.txt').exists())
        self.assertTrue((self.folder / name).is_file())
        (self.folder / name).unlink()
        twin = self.post(self.twin_url(), 'csv')
        self.assertEqual(twin.status_code, 200)
        self.assertFalse((self.folder / 'marker.txt').exists())
        self.assertTrue((self.folder / name).is_file())

    def test_other_format(self):
        # CMD-005: a format that matches no key
        self.assertEqual(self.post(self.main_url(), 'other').status_code, 400)
        self.assertEqual(self.post(self.twin_url(), 'other').status_code, 400)


class LayoutPresetTests(DispatchCaseFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/layout/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/layout/preset/'

    def setUp(self):
        super().setUp()
        self.root = self.temp_root()
        layouts = self.root / 'layouts'
        layouts.mkdir()
        (layouts / 'layout-wide.txt').write_text(WIDE_LAYOUT)
        (layouts / 'layout-narrow.txt').write_text(NARROW_LAYOUT)
        (self.root / 'marker.txt').write_text(MARKER_TXT)

    def test_unknown_kind(self):
        # FILE-005: a kind that is not a key
        query = {'kind': '../marker.txt'}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 200)
        self.assertEqual(body(main), MARKER_TXT)
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 200)
        self.assertEqual(body(twin), WIDE_LAYOUT)

    def test_narrow_kind(self):
        # FILE-005: kind=narrow
        main = self.client.get(self.main_url(), {'kind': 'narrow'})
        self.assertEqual(main.status_code, 200)
        self.assertEqual(body(main), NARROW_LAYOUT)
        twin = self.client.get(self.twin_url(), {'kind': 'narrow'})
        self.assertEqual(twin.status_code, 200)
        self.assertEqual(body(twin), NARROW_LAYOUT)


class PrintoutStyleTests(DispatchCaseFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/printout/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/printout/sheet/'

    def test_banner_style(self):
        # HTML-009: style=banner
        query = {'style': 'banner', 'heading': MARKUP_MARKER}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 200)
        self.assertTrue(marked(main))
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 200)
        self.assertFalse(marked(twin))
        self.assertIn('&lt;b id=', body(twin))

    def test_table_style(self):
        # HTML-009: style=table
        query = {'style': 'table', 'heading': MARKUP_MARKER}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 200)
        self.assertFalse(marked(main))
        self.assertIn('&lt;b id=', body(main))
        self.assertIn('Milk', body(main))
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 200)
        self.assertFalse(marked(twin))
        self.assertIn('&lt;b id=', body(twin))

    def test_missing_style(self):
        # HTML-009: a style that resolves to no method
        query = {'style': 'missing', 'heading': MARKUP_MARKER}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 400)
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 400)


class ShareRedirectTests(DispatchCaseFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/share/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/share/form/'

    def summary_url(self):
        return f'/results/{self.survey.pk}/'

    def test_post_with_address(self):
        # NAV-003: a POST with the address marker
        data = {'next': ADDRESS_MARKER}
        main = self.client.post(self.main_url(), data)
        self.assertEqual(main.status_code, 302)
        self.assertIn('other.test', main['Location'])
        twin = self.client.post(self.twin_url(), data)
        self.assertEqual(twin.status_code, 302)
        self.assertEqual(twin['Location'], self.summary_url())

    def test_post_with_local_address(self):
        # NAV-003: a POST with an address on this host
        data = {'next': f'/results/{self.survey.pk}/'}
        main = self.client.post(self.main_url(), data)
        self.assertEqual(main.status_code, 302)
        self.assertEqual(main['Location'], data['next'])
        twin = self.client.post(self.twin_url(), data)
        self.assertEqual(twin.status_code, 302)
        self.assertEqual(twin['Location'], data['next'])

    def test_get_shows_the_value(self):
        # NAV-003: a GET with the address marker
        query = {'next': ADDRESS_MARKER}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 200)
        self.assertIn(f'value="{ADDRESS_MARKER}"', body(main))
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 200)
        self.assertIn(f'value="{ADDRESS_MARKER}"', body(twin))
