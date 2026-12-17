import os

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.utils import timezone

from integrations.caching import HELD
from workspaces.models import Ballot, Option, Survey, Workspace


def has_password(value):
    if isinstance(value, dict):
        if 'password' in value:
            return True
        return any(has_password(item) for item in value.values())
    if isinstance(value, list):
        return any(has_password(item) for item in value)
    return False


class PeopleRecordTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        workspace = Workspace.objects.create(name='North', slug='north')
        cls.survey = Survey.objects.create(
            workspace=workspace,
            author=cls.ada,
            title='Week',
            opens_at=timezone.now(),
        )

    def setUp(self):
        self.client.force_login(self.ada)

    def test_main_person(self):
        # INFO-001 main: person
        path = f'/api/people/{self.ada.pk}/'
        self.client.logout()
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        shown = self.client.get(path)
        self.assertEqual(shown.status_code, 200)
        self.assertTrue(has_password(shown.json()))

    def test_variant_survey(self):
        # INFO-001 variant: SurveyFullSerializer
        path = f'/api/surveys/{self.survey.pk}/full/'
        shown = self.client.get(path)
        self.assertEqual(shown.status_code, 200)
        self.assertEqual(shown.json()['title'], 'Week')
        self.assertTrue(has_password(shown.json()))

    def test_twin_card(self):
        # INFO-001 twin: PersonCardSerializer
        path = f'/api/people/{self.ada.pk}/card/'
        shown = self.client.get(path)
        self.assertEqual(shown.status_code, 200)
        self.assertEqual(shown.json()['username'], 'ada')
        self.assertFalse(has_password(shown.json()))


class StatusPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')

    def setUp(self):
        self.client.force_login(self.ada)
        self.previous = os.environ.get('STATUS_MARK')
        os.environ['STATUS_MARK'] = 'weekday'
        self.addCleanup(self._restore_mark)

    def _restore_mark(self):
        if self.previous is None:
            os.environ.pop('STATUS_MARK', None)
        else:
            os.environ['STATUS_MARK'] = self.previous

    def test_main_status(self):
        # INFO-002 main: status
        path = '/integrations/status/'
        self.client.logout()
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        shown = self.client.get(path)
        self.assertEqual(shown.status_code, 200)
        self.assertEqual(shown.json().get('STATUS_MARK'), 'weekday')

    def test_variant_settings(self):
        # INFO-002 variant: settings_dump
        shown = self.client.get('/integrations/status/settings/')
        self.assertEqual(shown.status_code, 200)
        self.assertTrue('SECRET_KEY' in shown.json())

    def test_twin_version(self):
        # INFO-002 twin: version
        shown = self.client.get('/integrations/status/version/')
        self.assertEqual(shown.status_code, 200)
        body = shown.json()
        self.assertEqual(body.get('application'), 'polls')
        self.assertTrue(body.get('python'))
        self.assertFalse('STATUS_MARK' in body)
        self.assertFalse('SECRET_KEY' in body)


class ErrorDetailTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        workspace = Workspace.objects.create(name='North', slug='north')
        cls.survey = Survey.objects.create(
            workspace=workspace,
            author=cls.ada,
            title='Week',
            opens_at=timezone.now(),
        )

    def setUp(self):
        self.client.force_login(self.ada)

    def test_main_report(self):
        # INFO-003 main: report
        path = '/integrations/report/'
        self.client.logout()
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        shown = self.client.get(path, {'id': self.survey.pk})
        self.assertEqual(shown.status_code, 200)
        self.assertEqual(shown.json()['title'], 'Week')
        failed = self.client.get(path, {'id': 0})
        self.assertIn('errors.py', failed.content.decode())

    @override_settings(DEBUG=True)
    def test_variant_handler(self):
        # INFO-003 variant: detailed_handler
        missing = self.client.get('/api/people/999999/card/')
        self.assertEqual(missing.status_code, 404)
        body = missing.json()
        self.assertIn('SELECT', body.get('query', ''))
        self.assertTrue(body.get('error'))

    def test_twin_summary(self):
        # INFO-003 twin: summary
        path = '/integrations/summary/'
        shown = self.client.get(path, {'id': self.survey.pk})
        self.assertEqual(shown.status_code, 200)
        self.assertEqual(shown.json()['title'], 'Week')
        failed = self.client.get(path, {'id': 0})
        text = failed.content.decode()
        self.assertEqual(failed.status_code, 400)
        self.assertIn('Reference', text)
        self.assertNotIn('errors.py', text)
        self.assertNotIn('SELECT', text)


class CachedRecordTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.ben = user.objects.create_user('ben', password='benpassword')
        workspace = Workspace.objects.create(name='North', slug='north')
        cls.ada_survey = Survey.objects.create(
            workspace=workspace,
            author=cls.ada,
            title='Ada week',
            opens_at=timezone.now(),
        )
        cls.ben_survey = Survey.objects.create(
            workspace=workspace,
            author=cls.ben,
            title='Ben week',
            opens_at=timezone.now(),
        )
        ada_option = Option.objects.create(
            survey=cls.ada_survey, text='morning', position=0,
        )
        ben_option = Option.objects.create(
            survey=cls.ben_survey, text='evening', position=0,
        )
        cls.ada_ballot = Ballot.objects.create(
            survey=cls.ada_survey,
            option=ada_option,
            voter=cls.ada,
            cast_at=timezone.now(),
        )
        cls.ben_ballot = Ballot.objects.create(
            survey=cls.ben_survey,
            option=ben_option,
            voter=cls.ben,
            cast_at=timezone.now(),
        )

    def setUp(self):
        cache.clear()
        HELD.clear()
        self.client.force_login(self.ada)

    def test_main_votes(self):
        # INFO-004 main: my_votes
        path = '/integrations/my-votes/'
        self.client.logout()
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        first = self.client.get(path)
        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.json()['rows'], [self.ada_ballot.pk])
        self.client.force_login(self.ben)
        second = self.client.get(path)
        self.assertEqual(second.json()['rows'], [self.ada_ballot.pk])

    def test_variant_surveys(self):
        # INFO-004 variant: surveys_for_request
        path = '/integrations/my-surveys/'
        first = self.client.get(path)
        self.assertEqual(first.json()['rows'], ['Ada week'])
        self.client.force_login(self.ben)
        second = self.client.get(path)
        self.assertEqual(second.json()['rows'], ['Ada week'])

    def test_twin_votes(self):
        # INFO-004 twin: own_votes
        path = '/integrations/own-votes/'
        first = self.client.get(path)
        self.assertEqual(first.json()['rows'], [self.ada_ballot.pk])
        self.client.force_login(self.ben)
        second = self.client.get(path)
        self.assertEqual(second.json()['rows'], [self.ben_ballot.pk])
