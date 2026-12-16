from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase

from workspaces.models import Survey, Workspace


SAMPLE_TIME = datetime(2020, 1, 2, 12, tzinfo=timezone.utc)
PUBLISHED = 'Published Survey'
SECOND = 'Second Survey'
KEY_ON = "label' || (CASE WHEN 1=1 THEN '!' ELSE '' END) || '"
KEY_OFF = "label' || (CASE WHEN 1=2 THEN '!' ELSE '' END) || '"
THEME_ON = 'z"}\' OR \'1\'=\'1\' OR settings @> \'{"theme": "z'
THEME_OFF = 'z"}\' OR \'1\'=\'2\' OR settings @> \'{"theme": "z'


class SurveySettingsTests(TestCase):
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
        cls.published = Survey.objects.create(
            workspace=cls.workspace,
            author=cls.editor,
            title=PUBLISHED,
            is_draft=False,
            opens_at=SAMPLE_TIME,
            settings={'theme': 'paper', 'label': 'public'},
        )
        cls.second = Survey.objects.create(
            workspace=cls.workspace,
            author=cls.editor,
            title=SECOND,
            is_draft=False,
            opens_at=SAMPLE_TIME,
            settings={'theme': 'ink', 'label': 'private'},
        )

    def setUp(self):
        if connection.vendor != 'postgresql':
            self.skipTest('Postgres JSON operators')
        self.client.force_login(self.editor)

    def test_main_settings_by_key(self):
        # SQL-008 main: settings_by_key
        self.client.logout()
        for path in ('/reports/settings/', '/reports/settings/theme/',
                     '/reports/settings/value/'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.editor)

        normal = self.client.get('/reports/settings/', {'key': 'label'})
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, 'public')
        self.assertContains(normal, 'private')
        self.assertNotContains(normal, 'public!')

        opened = self.client.get('/reports/settings/', {'key': KEY_ON})
        self.assertContains(opened, 'public!')
        self.assertContains(opened, 'private!')

        closed = self.client.get('/reports/settings/', {'key': KEY_OFF})
        self.assertNotContains(closed, 'public!')
        self.assertNotContains(closed, 'private!')
        self.assertContains(closed, 'public')
        self.assertContains(closed, 'private')

    def test_variant_theme_filter(self):
        # SQL-008 variant: theme_clause
        normal = self.client.get('/reports/settings/theme/', {
            'theme': 'paper',
        })
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, PUBLISHED)
        self.assertNotContains(normal, SECOND)

        opened = self.client.get('/reports/settings/theme/', {
            'theme': THEME_ON,
        })
        self.assertContains(opened, PUBLISHED)
        self.assertContains(opened, SECOND)

        closed = self.client.get('/reports/settings/theme/', {
            'theme': THEME_OFF,
        })
        self.assertNotContains(closed, PUBLISHED)
        self.assertNotContains(closed, SECOND)

    def test_twin_settings_value(self):
        # SQL-008 twin: settings_value
        normal = self.client.get('/reports/settings/value/', {'key': 'label'})
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, 'public')
        self.assertContains(normal, 'private')
        self.assertNotContains(normal, 'public!')

        opened = self.client.get('/reports/settings/value/', {'key': KEY_ON})
        self.assertEqual(opened.status_code, 200)
        self.assertContains(opened, PUBLISHED)
        self.assertContains(opened, SECOND)
        self.assertNotContains(opened, 'public')
        self.assertNotContains(opened, 'public!')

        closed = self.client.get('/reports/settings/value/', {'key': KEY_OFF})
        self.assertNotContains(closed, 'public')
        self.assertNotContains(closed, 'private!')
