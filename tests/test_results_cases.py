import sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
import tempfile

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings

from workspaces.models import Membership, Option, Survey, Workspace


SAMPLE_TIME = datetime(2020, 1, 2, 12, tzinfo=timezone.utc)
MARKUP_MARKER = '<b id="polls-marker">m</b>'
SQL_EXPRESSION = '(SELECT 6*7)'
ADDRESS_MARKER = 'https://other.test/'
SUMMARY_CSV = 'text,votes\nMilk,30\n'
VOTES_CSV = 'text,votes\nTea,10\n'
MARKER_TXT = 'parent-marker\n'
MARKER_CSV = 'part-marker\n'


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


class ResultCaseFixture(TestCase):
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


class ChartCaptionTests(ResultCaseFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/figure/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/figure/label/'

    def test_column_kind(self):
        # HTML-008: kind=column
        query = {'kind': 'column', 'caption': MARKUP_MARKER}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 200)
        self.assertTrue(marked(main))
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 200)
        self.assertFalse(marked(twin))
        self.assertIn('&lt;b id=', body(twin))

    def test_bar_kind(self):
        # HTML-008: kind=bar
        query = {'kind': 'bar', 'caption': MARKUP_MARKER}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 200)
        self.assertTrue(marked(main))
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 200)
        self.assertFalse(marked(twin))
        self.assertIn('&lt;b id=', body(twin))

    def test_pie_kind(self):
        # HTML-008: kind=pie
        query = {'kind': 'pie', 'caption': MARKUP_MARKER}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 200)
        self.assertFalse(marked(main))
        self.assertIn('&lt;b id=', body(main))
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 200)
        self.assertFalse(marked(twin))
        self.assertIn('&lt;b id=', body(twin))

    def test_other_kind(self):
        # HTML-008: a kind that matches no case
        query = {'kind': 'other', 'caption': MARKUP_MARKER}
        self.assertEqual(
            self.client.get(self.main_url(), query).status_code, 400,
        )
        self.assertEqual(
            self.client.get(self.twin_url(), query).status_code, 400,
        )


class SheetDownloadTests(ResultCaseFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/sheet/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/sheet/file/'

    def setUp(self):
        super().setUp()
        if sys.platform == 'win32':
            self.skipTest('the sheet pages read files')
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(override_settings(RESULT_FILES_DIR=str(self.root)))
        self.folder = self.root / str(self.survey.pk)
        self.folder.mkdir()
        (self.folder / 'summary.csv').write_text(SUMMARY_CSV)
        (self.folder / 'votes.csv').write_text(VOTES_CSV)
        (self.root / 'marker.txt').write_text(MARKER_TXT)

    def test_default_type(self):
        # FILE-004: the default case with a path marker
        query = {'name': '../marker.txt'}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 200)
        self.assertEqual(body(main), MARKER_TXT)
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 404)

    def test_default_type_normal(self):
        # FILE-004: the default case with a listed file
        query = {'name': 'votes.csv'}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 200)
        self.assertEqual(body(main), VOTES_CSV)
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 200)
        self.assertEqual(body(twin), VOTES_CSV)

    def test_summary_type(self):
        # FILE-004: type=summary
        query = {'type': 'summary', 'name': '../marker.txt'}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 200)
        self.assertEqual(body(main), SUMMARY_CSV)
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 200)
        self.assertEqual(body(twin), SUMMARY_CSV)

    def test_votes_type(self):
        # FILE-004: type=votes
        main = self.client.get(self.main_url(), {'type': 'votes'})
        self.assertEqual(main.status_code, 200)
        self.assertEqual(body(main), VOTES_CSV)
        twin = self.client.get(self.twin_url(), {'type': 'votes'})
        self.assertEqual(twin.status_code, 200)
        self.assertEqual(body(twin), VOTES_CSV)


class ContinueTests(ResultCaseFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/next/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/continue/'

    def summary_url(self):
        return f'/results/{self.survey.pk}/'

    def test_back_with_address(self):
        # NAV-002: step=back with the guard true
        query = {'step': 'back', 'next': ADDRESS_MARKER}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 302)
        self.assertIn('other.test', main['Location'])
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 302)
        self.assertEqual(twin['Location'], self.summary_url())

    def test_back_with_local_address(self):
        # NAV-002: step=back with an address on this host
        query = {'step': 'back', 'next': f'/results/{self.survey.pk}/options/'}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main['Location'], query['next'])
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin['Location'], query['next'])

    def test_back_without_address(self):
        # NAV-002: step=back with the guard false
        query = {'step': 'back', 'next': ''}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main['Location'], self.summary_url())
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin['Location'], self.summary_url())

    def test_other_step(self):
        # NAV-002: a step that matches no case
        query = {'step': 'other', 'next': ADDRESS_MARKER}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main['Location'], self.summary_url())
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin['Location'], self.summary_url())


class ColumnReportTests(ResultCaseFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/column/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/column/report/'

    def test_default_column(self):
        # SQL-012: the default case
        main = self.client.get(self.main_url(), {'column': SQL_EXPRESSION})
        self.assertEqual(main.status_code, 200)
        self.assertIn('Milk 42', body(main))
        self.assertIn('outside the usual list', body(main))
        twin = self.client.get(self.twin_url(), {'column': SQL_EXPRESSION})
        self.assertEqual(twin.status_code, 400)

    def test_votes_column(self):
        # SQL-012: column=votes
        main = self.client.get(self.main_url(), {'column': 'votes'})
        self.assertEqual(main.status_code, 200)
        self.assertIn('Milk 30', body(main))
        self.assertIn('Tea 10', body(main))
        twin = self.client.get(self.twin_url(), {'column': 'votes'})
        self.assertEqual(twin.status_code, 200)
        self.assertIn('Milk 30', body(twin))
        self.assertIn('Tea 10', body(twin))

    def test_position_column(self):
        # SQL-012: column=position
        main = self.client.get(self.main_url(), {'column': 'position'})
        self.assertEqual(main.status_code, 200)
        self.assertIn('Milk 5', body(main))
        self.assertIn('Tea 9', body(main))
        twin = self.client.get(self.twin_url(), {'column': 'position'})
        self.assertEqual(twin.status_code, 200)
        self.assertIn('Milk 5', body(twin))
        self.assertIn('Tea 9', body(twin))


class SurveyPartTests(ResultCaseFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/part/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/part/download/'

    def setUp(self):
        super().setUp()
        if sys.platform == 'win32':
            self.skipTest('the part pages read files')
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(override_settings(RESULT_FILES_DIR=str(self.root)))
        self.folder = self.root / str(self.survey.pk)
        self.folder.mkdir()
        (self.folder / 'summary.csv').write_text(SUMMARY_CSV)
        (self.folder / 'votes.csv').write_text(VOTES_CSV)
        (self.root / 'marker.csv').write_text(MARKER_CSV)

    def test_else_branch(self):
        # FILE-006: an unlisted part with a path marker
        query = {'part': '../marker'}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 200)
        self.assertEqual(body(main), MARKER_CSV)
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 404)

    def test_summary_part(self):
        # FILE-006: part=summary
        main = self.client.get(self.main_url(), {'part': 'summary'})
        self.assertEqual(main.status_code, 200)
        self.assertEqual(body(main), SUMMARY_CSV)
        twin = self.client.get(self.twin_url(), {'part': 'summary'})
        self.assertEqual(twin.status_code, 200)
        self.assertEqual(body(twin), SUMMARY_CSV)

    def test_votes_part(self):
        # FILE-006: part=votes
        main = self.client.get(self.main_url(), {'part': 'votes'})
        self.assertEqual(main.status_code, 200)
        self.assertEqual(body(main), VOTES_CSV)
        twin = self.client.get(self.twin_url(), {'part': 'votes'})
        self.assertEqual(twin.status_code, 200)
        self.assertEqual(body(twin), VOTES_CSV)
