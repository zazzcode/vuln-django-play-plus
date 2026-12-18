import sys
from datetime import datetime, timezone
from pathlib import Path
import tempfile

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.utils.text import slugify

from workspaces.models import Ballot, Membership, Option, Survey, Workspace


SAMPLE_TIME = datetime(2020, 1, 2, 12, tzinfo=timezone.utc)
SQL_MARKER = "%' OR 1=1 --"
COMMAND_MARKER = 'x; printf polls-marker > marker.txt #'
OPTION_TEXTS = ('Milk', 'Tea', 'Bread')
# Fixed password strings for the two voters, so the order is the same in
# Python and in the database whatever collation it uses.
CLEO_PASSWORD = 'pbkdf2_sha256$alpha'
DAN_PASSWORD = 'pbkdf2_sha256$beta'


class ResultFixture(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.ben = user.objects.create_user('ben', password='benpassword')
        cls.cleo = user.objects.create_user('cleo', password='cleopassword')
        cls.dan = user.objects.create_user('dan', password='danpassword')
        north = Workspace.objects.create(name='North', slug='north')
        south = Workspace.objects.create(name='South', slug='south')
        Membership.objects.create(
            workspace=north, user=cls.ada, role=Membership.Role.OWNER,
        )
        Membership.objects.create(
            workspace=south, user=cls.ben, role=Membership.Role.OWNER,
        )
        Membership.objects.create(
            workspace=north, user=cls.cleo, role=Membership.Role.VOTER,
        )
        cls.survey = Survey.objects.create(
            workspace=north, author=cls.ada, title='Week',
            opens_at=SAMPLE_TIME,
        )
        cls.other_survey = Survey.objects.create(
            workspace=south, author=cls.ben, title='Month',
            opens_at=SAMPLE_TIME,
        )
        cls.milk = Option.objects.create(
            survey=cls.survey, text='Milk', votes=3, position=0,
        )
        Option.objects.create(
            survey=cls.survey, text='Tea', votes=1, position=1,
        )
        Option.objects.create(
            survey=cls.other_survey, text='Bread', votes=5, position=0,
        )
        user.objects.filter(pk=cls.cleo.pk).update(password=CLEO_PASSWORD)
        user.objects.filter(pk=cls.dan.pk).update(password=DAN_PASSWORD)
        cls.cleo.password = CLEO_PASSWORD
        cls.dan.password = DAN_PASSWORD
        Ballot.objects.create(
            survey=cls.survey, option=cls.milk, voter=cls.cleo,
            cast_at=datetime(2020, 1, 1, 9, tzinfo=timezone.utc),
        )
        Ballot.objects.create(
            survey=cls.survey, option=cls.milk, voter=cls.dan,
            cast_at=datetime(2020, 1, 3, 9, tzinfo=timezone.utc),
        )

    def options_shown(self, response):
        body = response.content.decode()
        return {name for name in OPTION_TEXTS if name in body}


class OptionModeCases:
    """The shared table of SQL-010 and SQL-011."""

    def setUp(self):
        self.client.force_login(self.ada)

    def test_text_branch(self):
        # the marker on the text branch
        query = {'mode': 'text', 'term': SQL_MARKER}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 200)
        self.assertIn('Bread', self.options_shown(main))
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 200)
        self.assertEqual(self.options_shown(twin), set())

    def test_votes_branch_with_marker(self):
        # the marker on the votes branch
        query = {'mode': 'votes', 'term': SQL_MARKER}
        self.assertEqual(
            self.client.get(self.main_url(), query).status_code, 400,
        )
        self.assertEqual(
            self.client.get(self.twin_url(), query).status_code, 400,
        )

    def test_votes_branch_with_number(self):
        # a number on the votes branch
        query = {'mode': 'votes', 'term': '2'}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 200)
        self.assertEqual(self.options_shown(main), {'Milk'})
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 200)
        self.assertEqual(self.options_shown(twin), {'Milk'})

    def test_other_branch(self):
        # a mode that matches no branch
        query = {'mode': 'other', 'term': 'a'}
        main = self.client.get(self.main_url(), query)
        self.assertEqual(main.status_code, 200)
        self.assertEqual(self.options_shown(main), set())
        twin = self.client.get(self.twin_url(), query)
        self.assertEqual(twin.status_code, 200)
        self.assertEqual(self.options_shown(twin), set())


class OptionsByModeTests(OptionModeCases, ResultFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/options/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/options/table/'


class OptionsBySearchTests(OptionModeCases, ResultFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/options/search/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/options/find/'


class PackScopeCases:
    """The shared table of CMD-003 and CMD-004."""

    def setUp(self):
        if sys.platform == 'win32':
            self.skipTest('the pack pages run tar')
        self.client.force_login(self.ada)
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(override_settings(RESULT_FILES_DIR=str(self.root)))
        self.folder = self.root / str(self.survey.pk)
        self.folder.mkdir()
        (self.folder / 'options.csv').write_text('text,votes\n')

    def post(self, url):
        return self.client.post(
            url, {'scope': self.scope, 'label': COMMAND_MARKER},
        )

    def test_all_scope(self):
        # the raw label on the all branch
        self.scope = 'all'
        archive = self.folder / f'{slugify(COMMAND_MARKER)}.tar'
        main = self.post(self.main_url())
        self.assertEqual(main.status_code, 200)
        self.assertEqual(
            (self.folder / 'marker.txt').read_text(), 'polls-marker',
        )
        (self.folder / 'marker.txt').unlink()
        self.assertFalse(archive.exists())
        twin = self.post(self.twin_url())
        self.assertEqual(twin.status_code, 200)
        self.assertFalse((self.folder / 'marker.txt').exists())
        self.assertTrue(archive.exists())

    def test_latest_scope(self):
        # the converted label on the latest branch
        self.scope = 'latest'
        archive = self.folder / f'{slugify(COMMAND_MARKER)}.tar'
        for url in (self.main_url(), self.twin_url()):
            with self.subTest(url=url):
                self.assertFalse(archive.exists())
                self.assertEqual(self.post(url).status_code, 200)
                self.assertFalse((self.folder / 'marker.txt').exists())
                self.assertTrue(archive.exists())
                archive.unlink()

    def test_other_scope(self):
        # a scope that matches no branch
        self.scope = 'other'
        archive = self.folder / 'results.tar'
        for url in (self.main_url(), self.twin_url()):
            with self.subTest(url=url):
                self.assertFalse(archive.exists())
                self.assertEqual(self.post(url).status_code, 200)
                self.assertFalse((self.folder / 'marker.txt').exists())
                self.assertTrue(archive.exists())
                archive.unlink()


class PackByScopeTests(PackScopeCases, ResultFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/pack/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/pack/named/'


class BundleByScopeTests(PackScopeCases, ResultFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/bundle/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/bundle/named/'


class BallotOrderCases:
    """The shared table of ORM-004 and ORM-005."""

    def setUp(self):
        self.client.force_login(self.ada)
        self.low_first = ['cleo', 'dan']
        self.high_first = ['dan', 'cleo']

    def listed(self, response):
        body = response.content.decode()
        found = sorted((body.index(name), name) for name in ('cleo', 'dan'))
        return [name for _, name in found]

    def test_no_case_matches(self):
        # a related field that matches no branch
        ascending = self.client.get(
            self.main_url(), {'order': 'voter__password'},
        )
        descending = self.client.get(
            self.main_url(), {'order': '-voter__password'},
        )
        self.assertEqual(ascending.status_code, 200)
        self.assertEqual(descending.status_code, 200)
        self.assertEqual(self.listed(ascending), self.low_first)
        self.assertEqual(self.listed(descending), self.high_first)
        first = self.client.get(
            self.twin_url(), {'order': 'voter__password'},
        )
        second = self.client.get(
            self.twin_url(), {'order': '-voter__password'},
        )
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(self.listed(first), self.listed(second))

    def test_recent_order(self):
        # the recent branch
        for url in (self.main_url(), self.twin_url()):
            with self.subTest(url=url):
                response = self.client.get(url, {'order': 'recent'})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(self.listed(response), ['dan', 'cleo'])

    def test_voter_order(self):
        # the voter branch
        for url in (self.main_url(), self.twin_url()):
            with self.subTest(url=url):
                response = self.client.get(url, {'order': 'voter'})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(self.listed(response), ['cleo', 'dan'])


class BallotListTests(BallotOrderCases, ResultFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/ballots/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/ballots/table/'


class BallotRowTests(BallotOrderCases, ResultFixture):
    def main_url(self):
        return f'/results/{self.survey.pk}/ballots/rows/'

    def twin_url(self):
        return f'/results/{self.survey.pk}/ballots/grid/'


class ResultAccessTests(ResultFixture):
    """AC6: every route needs an owner or editor of the survey workspace."""

    def routes(self):
        pk = self.survey.pk
        return [
            ('get', f'/results/{pk}/'),
            ('get', f'/results/{pk}/options/'),
            ('get', f'/results/{pk}/options/table/'),
            ('get', f'/results/{pk}/options/search/'),
            ('get', f'/results/{pk}/options/find/'),
            ('post', f'/results/{pk}/pack/'),
            ('post', f'/results/{pk}/pack/named/'),
            ('post', f'/results/{pk}/bundle/'),
            ('post', f'/results/{pk}/bundle/named/'),
            ('get', f'/results/{pk}/ballots/'),
            ('get', f'/results/{pk}/ballots/table/'),
            ('get', f'/results/{pk}/ballots/rows/'),
            ('get', f'/results/{pk}/ballots/grid/'),
            ('get', f'/results/{pk}/figure/'),
            ('get', f'/results/{pk}/figure/label/'),
            ('get', f'/results/{pk}/sheet/'),
            ('get', f'/results/{pk}/sheet/file/'),
            ('get', f'/results/{pk}/next/'),
            ('get', f'/results/{pk}/continue/'),
            ('get', f'/results/{pk}/column/'),
            ('get', f'/results/{pk}/column/report/'),
            ('get', f'/results/{pk}/part/'),
            ('get', f'/results/{pk}/part/download/'),
            ('post', f'/results/{pk}/export/'),
            ('post', f'/results/{pk}/export/note/'),
            ('get', f'/results/{pk}/layout/'),
            ('get', f'/results/{pk}/layout/preset/'),
            ('get', f'/results/{pk}/printout/'),
            ('get', f'/results/{pk}/printout/sheet/'),
            ('get', f'/results/{pk}/share/'),
            ('post', f'/results/{pk}/share/'),
            ('get', f'/results/{pk}/share/form/'),
            ('post', f'/results/{pk}/share/form/'),
            ('get', f'/results/{pk}/card/'),
            ('get', f'/results/{pk}/card/tile/'),
            ('post', f'/results/{pk}/lookup/'),
            ('post', f'/results/{pk}/lookup/rows/'),
            ('post', f'/results/{pk}/review/'),
            ('post', f'/results/{pk}/review/done/'),
        ]

    def test_member_without_the_role_gets_404(self):
        # AC6
        self.client.force_login(self.ben)
        for method, path in self.routes():
            with self.subTest(path=path):
                response = getattr(self.client, method)(path)
                self.assertEqual(response.status_code, 404)

    def test_voter_member_gets_404(self):
        # AC6
        self.client.force_login(self.cleo)
        for method, path in self.routes():
            with self.subTest(path=path):
                response = getattr(self.client, method)(path)
                self.assertEqual(response.status_code, 404)

    def test_owner_opens_the_summary(self):
        # AC1
        self.client.force_login(self.ada)
        response = self.client.get(f'/results/{self.survey.pk}/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Week')

    def test_signed_out_member_goes_to_login(self):
        self.client.logout()
        for method, path in self.routes():
            with self.subTest(path=path):
                response = getattr(self.client, method)(path)
                self.assertEqual(response.status_code, 302)
