import json
from datetime import datetime, timezone
from html.parser import HTMLParser

from django.contrib.auth import get_user_model
from django.test import TestCase

from workspaces.models import Membership, Option, Survey, Workspace


SAMPLE_TIME = datetime(2020, 1, 2, 12, tzinfo=timezone.utc)
SQL_MARKER = "x' OR 1=1 --"
MARKUP_MARKER = '<b id="polls-marker">m</b>'
ADDRESS_MARKER = 'https://other.test/'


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
    return response.content.decode()


class JoinCaseFixture(TestCase):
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
        cls.other_survey = Survey.objects.create(
            workspace=south, author=cls.ben, title='Month',
            opens_at=SAMPLE_TIME,
        )
        Option.objects.create(
            survey=cls.survey, text='Milk', votes=30, position=5,
        )
        Option.objects.create(
            survey=cls.survey, text='Tea', votes=10, position=9,
        )
        Option.objects.create(
            survey=cls.other_survey, text='Bread', votes=5, position=1,
        )

    def setUp(self):
        self.client.force_login(self.ada)


class SummaryCardTests(JoinCaseFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/card/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/card/tile/'

    def test_custom_style(self):
        # HTML-010: style=custom
        query = {'style': 'custom', 'text': MARKUP_MARKER}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 200)
        self.assertTrue(marked(main))
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 200)
        self.assertFalse(marked(twin))
        self.assertIn('&lt;b id=', body(twin))

    def test_draft_style(self):
        # HTML-010: style=draft
        query = {'style': 'draft', 'text': MARKUP_MARKER}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 200)
        self.assertFalse(marked(main))
        self.assertIn('&lt;b id=', body(main))
        self.assertIn('badge final', body(main))
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 200)
        self.assertFalse(marked(twin))
        self.assertIn('badge draft', body(twin))
        self.assertIn('Week', body(twin))
        self.assertNotIn('polls-marker', body(twin))


class OptionLookupTests(JoinCaseFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/lookup/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/lookup/rows/'

    def post(self, url, field, value):
        return self.client.post(
            f'{url}?field={field}', json.dumps({'value': value}),
            content_type='application/json',
        )

    def post_bytes(self, url):
        return self.client.post(
            url, b'{"value": "\xff"}', content_type='application/json',
        )

    def texts(self, response):
        return {row['text'] for row in response.json()['rows']}

    def test_text_field(self):
        # SQL-013: field=text with the marker
        main = self.post(self.main_url(), 'text', SQL_MARKER)
        self.assertEqual(main.status_code, 200)
        self.assertIn('Bread', self.texts(main))
        twin = self.post(self.twin_url(), 'text', SQL_MARKER)
        self.assertEqual(twin.status_code, 200)
        self.assertEqual(self.texts(twin), set())

    def test_votes_field(self):
        # SQL-013: field=votes with a number
        for url in (self.main_url(), self.twin_url()):
            with self.subTest(url=url):
                response = self.post(url, 'votes', 2)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(self.texts(response), {'Milk', 'Tea'})

    def test_votes_field_with_marker(self):
        # SQL-013: field=votes with the marker
        main = self.post(self.main_url(), 'votes', SQL_MARKER)
        self.assertEqual(main.status_code, 400)
        twin = self.post(self.twin_url(), 'votes', SQL_MARKER)
        self.assertEqual(twin.status_code, 400)

    def test_body_not_utf8(self):
        # SQL-013: a body that is not UTF-8 takes the same branches
        for url in (self.main_url(), self.twin_url()):
            with self.subTest(url=url):
                self.assertEqual(
                    self.post_bytes(f'{url}?field=votes').status_code, 400,
                )
                response = self.post_bytes(f'{url}?field=text')
                self.assertEqual(response.status_code, 200)
                self.assertEqual(self.texts(response), set())


class ReviewFinishTests(JoinCaseFixture):
    def main_url(self, query=''):
        return f'/results/{self.survey.pk}/review/{query}'

    def twin_url(self, query=''):
        return f'/results/{self.survey.pk}/review/done/{query}'

    def summary_url(self):
        return f'/results/{self.survey.pk}/'

    def post(self, url, then):
        return self.client.post(
            url, json.dumps({'then': then}),
            content_type='application/json',
        )

    def reviewed(self):
        return Survey.objects.get(pk=self.survey.pk).settings.get('reviewed')

    def clear_reviewed(self):
        survey = Survey.objects.get(pk=self.survey.pk)
        survey.settings.pop('reviewed', None)
        survey.save(update_fields=['settings'])

    def test_then_next_with_address(self):
        # NAV-004: then=next with the address marker
        query = f'?next={ADDRESS_MARKER}'
        main = self.post(self.main_url(query), 'next')
        self.assertEqual(main.status_code, 302)
        self.assertIn('other.test', main['Location'])
        twin = self.post(self.twin_url(query), 'next')
        self.assertEqual(twin.status_code, 302)
        self.assertEqual(twin['Location'], self.summary_url())

    def test_then_next_with_local_address(self):
        # NAV-004: then=next with an address on this host
        target = f'/results/{self.survey.pk}/options/'
        query = f'?next={target}'
        main = self.post(self.main_url(query), 'next')
        self.assertEqual(main.status_code, 302)
        self.assertEqual(main['Location'], target)
        twin = self.post(self.twin_url(query), 'next')
        self.assertEqual(twin.status_code, 302)
        self.assertEqual(twin['Location'], target)

    def test_then_summary(self):
        # NAV-004: then=summary
        query = f'?next={ADDRESS_MARKER}'
        main = self.post(self.main_url(query), 'summary')
        self.assertEqual(main.status_code, 302)
        self.assertEqual(main['Location'], self.summary_url())
        self.assertTrue(self.reviewed())
        self.clear_reviewed()
        self.assertIsNone(self.reviewed())
        twin = self.post(self.twin_url(query), 'summary')
        self.assertEqual(twin.status_code, 302)
        self.assertEqual(twin['Location'], self.summary_url())
        self.assertTrue(self.reviewed())

    def test_body_not_utf8(self):
        # NAV-004: a body that is not UTF-8 falls to the summary
        for url in (self.main_url(), self.twin_url()):
            with self.subTest(url=url):
                response = self.client.post(
                    url, b'{"then": "\xff"}', content_type='application/json',
                )
                self.assertEqual(response.status_code, 302)
                self.assertEqual(response['Location'], self.summary_url())
