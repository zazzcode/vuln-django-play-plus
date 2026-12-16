from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.test import TestCase

from workspaces.models import Survey, Workspace


SAMPLE_TIME = datetime(2020, 1, 2, 12, tzinfo=timezone.utc)
CRAFTED_TITLE = "zz%%' OR is_draft --"
CRAFTED_AUTHOR = "zz') OR is_draft --"
EMPTY_MESSAGE = 'No surveys matched the request.'


class SurveyTitleSearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.editor = get_user_model().objects.create_user(
            username='editor',
            email='editor@example.invalid',
            password='editorpassword',
        )
        cls.workspace = Workspace.objects.create(
            slug='titles', name='Titles',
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

    def setUp(self):
        self.client.force_login(self.editor)

    def test_main_survey_titles(self):
        # SQL-002 main: survey_titles on /reports/surveys/
        self.client.logout()
        for path in ('/reports/surveys/', '/reports/surveys/by-author/',
                     '/reports/surveys/lookup/'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.editor)

        normal = self.client.get('/reports/surveys/', {'title': 'Published'})
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, self.published.title)
        self.assertNotContains(normal, self.draft.title)

        crafted = self.client.get(
            '/reports/surveys/', {'title': CRAFTED_TITLE},
        )
        self.assertEqual(crafted.status_code, 200)
        self.assertContains(crafted, self.draft.title)
        self.assertNotContains(crafted, self.published.title)

    def test_variant_surveys_by_author(self):
        # SQL-002 variant: SurveyReportManager.written_by
        normal = self.client.get(
            '/reports/surveys/by-author/', {'author': 'editor'},
        )
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, self.published.title)
        self.assertNotContains(normal, self.draft.title)

        crafted = self.client.get(
            '/reports/surveys/by-author/', {'author': CRAFTED_AUTHOR},
        )
        self.assertEqual(crafted.status_code, 200)
        self.assertContains(crafted, self.draft.title)
        self.assertNotContains(crafted, self.published.title)

    def test_twin_survey_lookup(self):
        # SQL-002 twin: survey_lookup on /reports/surveys/lookup/
        normal = self.client.get(
            '/reports/surveys/lookup/', {'title': 'Published'},
        )
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, self.published.title)
        self.assertNotContains(normal, self.draft.title)

        for value in (CRAFTED_TITLE, CRAFTED_AUTHOR):
            with self.subTest(value=value):
                crafted = self.client.get(
                    '/reports/surveys/lookup/', {'title': value},
                )
                self.assertEqual(crafted.status_code, 200)
                self.assertNotContains(crafted, self.published.title)
                self.assertNotContains(crafted, self.draft.title)
                self.assertContains(crafted, EMPTY_MESSAGE)
