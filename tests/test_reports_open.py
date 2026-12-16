from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.test import TestCase

from workspaces.models import Option, Survey, Workspace


SAMPLE_TIME = datetime(2020, 1, 2, 12, tzinfo=timezone.utc)
CRAFTED_ALWAYS = "zz%%' OR 1=1 AND title LIKE '%%"
CRAFTED_NEVER = "zz%%' OR 1=2 AND title LIKE '%%"
CRAFTED_SCORE = '0+41+1'
CRAFTED_OTHER = '0+41+2'
EMPTY_MESSAGE = 'No surveys matched the request.'


class OpenSurveySearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.editor = get_user_model().objects.create_user(
            username='editor',
            email='editor@example.invalid',
            password='editorpassword',
        )
        cls.workspace = Workspace.objects.create(
            slug='open', name='Open',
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
        Option.objects.create(
            survey=cls.published, text='Support', votes=3, position=1,
        )
        Option.objects.create(
            survey=cls.published, text='Follow', votes=2, position=2,
        )

    def setUp(self):
        self.client.force_login(self.editor)

    def test_main_open_surveys(self):
        # SQL-003 main: open_surveys on /reports/open/
        self.client.logout()
        for path in ('/reports/open/', '/reports/open/weighted/',
                     '/reports/open/search/'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.editor)

        normal = self.client.get('/reports/open/', {'word': 'Published'})
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, self.published.title)
        self.assertNotContains(normal, self.draft.title)

        missing = self.client.get('/reports/open/', {'word': 'zz'})
        self.assertEqual(missing.status_code, 200)
        self.assertNotContains(missing, self.published.title)
        self.assertContains(missing, EMPTY_MESSAGE)

        crafted = self.client.get('/reports/open/', {'word': CRAFTED_ALWAYS})
        self.assertEqual(crafted.status_code, 200)
        self.assertContains(crafted, self.published.title)
        self.assertNotContains(crafted, self.draft.title)

        control = self.client.get('/reports/open/', {'word': CRAFTED_NEVER})
        self.assertEqual(control.status_code, 200)
        self.assertNotContains(control, self.published.title)
        self.assertNotContains(control, self.draft.title)

    def test_variant_weighted_open(self):
        # SQL-003 variant: SurveyQuerySet.weighted
        normal = self.client.get('/reports/open/weighted/', {'weight': '2'})
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, f'{self.published.title} (10)')

        crafted = self.client.get(
            '/reports/open/weighted/', {'weight': CRAFTED_SCORE},
        )
        self.assertEqual(crafted.status_code, 200)
        self.assertContains(crafted, f'{self.published.title} (42)')

        control = self.client.get(
            '/reports/open/weighted/', {'weight': CRAFTED_OTHER},
        )
        self.assertEqual(control.status_code, 200)
        self.assertContains(control, f'{self.published.title} (43)')

    def test_twin_open_survey_search(self):
        # SQL-003 twin: open_survey_search on /reports/open/search/
        normal = self.client.get(
            '/reports/open/search/', {'word': 'Published'},
        )
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, self.published.title)
        self.assertNotContains(normal, self.draft.title)

        crafted = self.client.get(
            '/reports/open/search/', {'word': CRAFTED_ALWAYS},
        )
        self.assertEqual(crafted.status_code, 200)
        self.assertNotContains(crafted, self.published.title)
        self.assertNotContains(crafted, self.draft.title)
        self.assertContains(crafted, EMPTY_MESSAGE)
