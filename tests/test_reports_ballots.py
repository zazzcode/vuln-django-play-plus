from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.test import TestCase

from workspaces.models import Ballot, Option, Survey, Workspace


SAMPLE_TIME = datetime(2020, 1, 2, 12, tzinfo=timezone.utc)
CRAFTED_NOTE = "zz%' OR '1'='1"
CRAFTED_NONE = "zz%' OR '1'='2"
NOTE_SUPPORT = 'season great support'
NOTE_FIT = 'season poor fit'
NOTE_DRAFT = 'season strong support'


class BallotNoteSearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.editor = get_user_model().objects.create_user(
            username='editor',
            email='editor@example.invalid',
            password='editorpassword',
        )
        cls.first_voter = get_user_model().objects.create_user(
            username='first',
            email='first@example.invalid',
            password='voterpassword',
        )
        cls.second_voter = get_user_model().objects.create_user(
            username='second',
            email='second@example.invalid',
            password='voterpassword',
        )
        cls.third_voter = get_user_model().objects.create_user(
            username='third',
            email='third@example.invalid',
            password='voterpassword',
        )
        cls.workspace = Workspace.objects.create(
            slug='season', name='Season',
        )
        cls.published = Survey.objects.create(
            workspace=cls.workspace,
            author=cls.editor,
            title='Published Survey',
            is_draft=False,
            opens_at=SAMPLE_TIME,
        )
        cls.draft = Survey.objects.create(
            workspace=cls.workspace,
            author=cls.editor,
            title='Hidden Draft',
            is_draft=True,
            opens_at=SAMPLE_TIME,
        )
        cls.support = Option.objects.create(
            survey=cls.published, text='Support', votes=4, position=1,
        )
        cls.follow = Option.objects.create(
            survey=cls.published, text='Follow', votes=0, position=2,
        )
        cls.draft_option = Option.objects.create(
            survey=cls.draft, text='Support', votes=9, position=1,
        )
        Ballot.objects.create(
            survey=cls.published,
            option=cls.support,
            voter=cls.first_voter,
            note=NOTE_SUPPORT,
            cast_at=SAMPLE_TIME,
        )
        Ballot.objects.create(
            survey=cls.published,
            option=cls.follow,
            voter=cls.second_voter,
            note=NOTE_FIT,
            cast_at=SAMPLE_TIME,
        )
        Ballot.objects.create(
            survey=cls.draft,
            option=cls.draft_option,
            voter=cls.third_voter,
            note=NOTE_DRAFT,
            cast_at=SAMPLE_TIME,
        )

    def setUp(self):
        self.client.force_login(self.editor)

    def test_main_ballot_note_search(self):
        # SQL-001 main: ballot_search on /reports/ballots/
        self.client.logout()
        for path in ('/reports/ballots/', '/reports/activity/',
                     '/reports/history/'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.editor)

        normal = self.client.get('/reports/ballots/', {'note': 'support'})
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, NOTE_SUPPORT)
        self.assertContains(normal, NOTE_DRAFT)
        self.assertNotContains(normal, NOTE_FIT)

        crafted = self.client.get('/reports/ballots/', {'note': CRAFTED_NOTE})
        self.assertEqual(crafted.status_code, 200)
        self.assertContains(crafted, NOTE_SUPPORT)
        self.assertContains(crafted, NOTE_FIT)
        self.assertContains(crafted, NOTE_DRAFT)

        control = self.client.get('/reports/ballots/', {'note': CRAFTED_NONE})
        self.assertEqual(control.status_code, 200)
        self.assertNotContains(control, NOTE_SUPPORT)
        self.assertNotContains(control, NOTE_FIT)
        self.assertNotContains(control, NOTE_DRAFT)

    def test_variant_activity_filters(self):
        # SQL-001 variant: build_activity_sql and ActivityView
        normal = self.client.get('/reports/activity/', {'note': 'support'})
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, NOTE_SUPPORT)
        self.assertContains(normal, NOTE_DRAFT)
        self.assertNotContains(normal, NOTE_FIT)

        by_option = self.client.get(
            '/reports/activity/', {'option': 'Support'},
        )
        self.assertEqual(by_option.status_code, 200)
        self.assertContains(by_option, NOTE_SUPPORT)
        self.assertContains(by_option, NOTE_DRAFT)
        self.assertNotContains(by_option, NOTE_FIT)

        crafted = self.client.get('/reports/activity/', {'note': CRAFTED_NOTE})
        self.assertEqual(crafted.status_code, 200)
        self.assertContains(crafted, NOTE_SUPPORT)
        self.assertContains(crafted, NOTE_FIT)
        self.assertContains(crafted, NOTE_DRAFT)

        control = self.client.get('/reports/activity/', {'note': CRAFTED_NONE})
        self.assertEqual(control.status_code, 200)
        self.assertNotContains(control, NOTE_SUPPORT)
        self.assertNotContains(control, NOTE_FIT)
        self.assertNotContains(control, NOTE_DRAFT)

    def test_twin_history_search(self):
        # SQL-001 twin: build_history_sql and HistoryView
        normal = self.client.get('/reports/history/', {'note': 'support'})
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, NOTE_SUPPORT)
        self.assertContains(normal, NOTE_DRAFT)
        self.assertNotContains(normal, NOTE_FIT)

        for field in ('note', 'option'):
            with self.subTest(field=field):
                crafted = self.client.get(
                    '/reports/history/', {field: CRAFTED_NOTE},
                )
                self.assertEqual(crafted.status_code, 200)
                self.assertNotContains(crafted, NOTE_SUPPORT)
                self.assertNotContains(crafted, NOTE_FIT)
                self.assertNotContains(crafted, NOTE_DRAFT)
