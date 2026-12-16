from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.test import TestCase

from workspaces.models import Option, Survey, Workspace


SAMPLE_TIME = datetime(2020, 1, 2, 12, tzinfo=timezone.utc)
SORT_ASC = '(CASE WHEN 1=1 THEN votes ELSE -votes END)'
SORT_DESC = '(CASE WHEN 1=2 THEN votes ELSE -votes END)'
NAMES = ('Follow choice', 'Support choice', 'Later choice')


def listed_names(response):
    body = response.content.decode()
    found = [(body.index(name), name) for name in NAMES]
    found.sort()
    return [name for _, name in found]


class RankingOrderTests(TestCase):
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

    def test_main_ranking_order(self):
        # SQL-005 main: ranking on /reports/ranking/
        self.client.logout()
        for path in ('/reports/ranking/', '/reports/ranking/live/',
                     '/reports/ranking/board/'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.editor)

        normal = self.client.get('/reports/ranking/', {
            'sort': 'votes', 'dir': 'DESC',
        })
        self.assertEqual(normal.status_code, 200)
        self.assertEqual(listed_names(normal), [
            'Later choice', 'Support choice', 'Follow choice',
        ])

        ascending = self.client.get('/reports/ranking/', {'sort': SORT_ASC})
        descending = self.client.get('/reports/ranking/', {'sort': SORT_DESC})
        self.assertEqual(listed_names(ascending), [
            'Follow choice', 'Support choice', 'Later choice',
        ])
        self.assertEqual(listed_names(descending), [
            'Later choice', 'Support choice', 'Follow choice',
        ])

    def test_variant_live_ranking(self):
        # SQL-005 variant: RankingMixin.get_queryset
        ascending = self.client.get('/reports/ranking/live/', {
            'sort': SORT_ASC,
        })
        descending = self.client.get('/reports/ranking/live/', {
            'sort': SORT_DESC,
        })
        self.assertEqual(ascending.status_code, 200)
        self.assertEqual(descending.status_code, 200)
        self.assertEqual(listed_names(ascending), [
            'Follow choice', 'Support choice', 'Later choice',
        ])
        self.assertEqual(listed_names(descending), [
            'Later choice', 'Support choice', 'Follow choice',
        ])

    def test_twin_ranking_board(self):
        # SQL-005 twin: ranking_board
        normal = self.client.get('/reports/ranking/board/', {
            'sort': 'votes', 'dir': 'desc',
        })
        self.assertEqual(normal.status_code, 200)
        self.assertEqual(listed_names(normal), [
            'Later choice', 'Support choice', 'Follow choice',
        ])

        ascending = self.client.get('/reports/ranking/board/', {
            'sort': SORT_ASC,
        })
        descending = self.client.get('/reports/ranking/board/', {
            'sort': SORT_DESC,
        })
        self.assertEqual(listed_names(ascending), [
            'Later choice', 'Support choice', 'Follow choice',
        ])
        self.assertEqual(listed_names(descending), [
            'Later choice', 'Support choice', 'Follow choice',
        ])
