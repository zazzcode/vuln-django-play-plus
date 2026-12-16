from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.test import TestCase

from workspaces.models import Option, Survey, Workspace


SAMPLE_TIME = datetime(2020, 1, 2, 12, tzinfo=timezone.utc)
MATCH_ALL = '0) OR (1=1'
MATCH_NONE = '0) OR (1=2'
ADJUST_ALL = '0 OR 1=1'
ADJUST_NONE = '0 OR 1=2'


class OptionMaintenanceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.editor = get_user_model().objects.create_user(
            username='editor',
            email='editor@example.invalid',
            password='editorpassword',
        )
        cls.workspace = Workspace.objects.create(
            slug='season', name='Season',
        )
        cls.survey = Survey.objects.create(
            workspace=cls.workspace,
            author=cls.editor,
            title='Published Survey',
            is_draft=False,
            opens_at=SAMPLE_TIME,
        )
        cls.follow = Option.objects.create(
            survey=cls.survey, text='Follow choice', votes=1, position=1,
        )
        cls.support = Option.objects.create(
            survey=cls.survey, text='Support choice', votes=4, position=2,
        )
        cls.later = Option.objects.create(
            survey=cls.survey, text='Later choice', votes=9, position=3,
        )

    def setUp(self):
        self.client.force_login(self.editor)

    def votes(self):
        self.follow.refresh_from_db()
        self.support.refresh_from_db()
        self.later.refresh_from_db()
        return (self.follow.votes, self.support.votes, self.later.votes)

    def test_main_adjust_votes(self):
        # SQL-009 main: adjust_votes
        self.client.logout()
        for path in ('/reports/options/adjust/', '/reports/options/clear/',
                     '/reports/options/reset/'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.editor)

        normal = self.client.post('/reports/options/adjust/', {
            'amount': '3', 'option': str(self.support.pk),
        })
        self.assertEqual(normal.status_code, 200)
        self.assertEqual(self.votes(), (1, 7, 9))

        self.client.post('/reports/options/adjust/', {
            'amount': '1', 'option': ADJUST_ALL,
        })
        self.assertEqual(self.votes(), (2, 8, 10))

        before = self.votes()
        self.client.post('/reports/options/adjust/', {
            'amount': '1', 'option': ADJUST_NONE,
        })
        self.assertEqual(self.votes(), before)

    def test_variant_clear_options(self):
        # SQL-009 variant: clear_options
        kept = self.client.post('/reports/options/clear/', {
            'ids': MATCH_NONE,
        })
        self.assertEqual(kept.status_code, 200)
        self.assertEqual(Option.objects.count(), 3)

        normal = self.client.post('/reports/options/clear/', {
            'ids': str(self.follow.pk),
        })
        self.assertEqual(normal.status_code, 200)
        self.assertFalse(Option.objects.filter(pk=self.follow.pk).exists())
        self.assertEqual(Option.objects.count(), 2)

        self.client.post('/reports/options/clear/', {'ids': MATCH_ALL})
        self.assertEqual(Option.objects.count(), 0)

    def test_twin_reset_options(self):
        # SQL-009 twin: reset_options
        normal = self.client.post('/reports/options/reset/', {
            'ids': str(self.support.pk),
        })
        self.assertEqual(normal.status_code, 200)
        self.assertEqual(self.votes(), (1, 0, 9))
        self.assertEqual(Option.objects.count(), 3)

        crafted = self.client.post('/reports/options/reset/', {
            'ids': MATCH_ALL,
        })
        self.assertIn(crafted.status_code, (200, 400))
        self.assertEqual(self.votes(), (1, 0, 9))
        self.assertEqual(Option.objects.count(), 3)

        control = self.client.post('/reports/options/reset/', {
            'ids': MATCH_NONE,
        })
        self.assertIn(control.status_code, (200, 400))
        self.assertEqual(self.votes(), (1, 0, 9))
        self.assertEqual(Option.objects.count(), 3)
