from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import connection
from django.test import TestCase

from workspaces.models import Option, Survey, Workspace


SAMPLE_TIME = datetime(2020, 1, 2, 12, tzinfo=timezone.utc)
GROUP_NAME = 'clerks'
COLUMN_LIST = 'text,(SELECT name FROM auth_group)'


class TableListingTests(TestCase):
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
        cls.support = Option.objects.create(
            survey=cls.survey, text='Support choice', votes=4, position=1,
        )
        Group.objects.create(name=GROUP_NAME)

    def setUp(self):
        if connection.vendor != 'postgresql':
            self.skipTest('Postgres SQL composition')
        self.client.force_login(self.editor)

    def test_main_table_rows(self):
        # SQL-006 main: table_rows on /reports/tables/
        self.client.logout()
        for path in ('/reports/tables/', '/reports/columns/',
                     '/reports/tables/view/'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.editor)

        options = self.client.get('/reports/tables/', {
            'name': 'workspaces_option',
        })
        self.assertEqual(options.status_code, 200)
        self.assertContains(options, 'Support choice')
        self.assertNotContains(options, GROUP_NAME)

        other = self.client.get('/reports/tables/', {'name': 'auth_group'})
        self.assertEqual(other.status_code, 200)
        self.assertContains(other, GROUP_NAME)
        self.assertNotContains(other, 'Support choice')

    def test_variant_column_list(self):
        # SQL-006 variant: select_columns
        normal = self.client.get('/reports/columns/', {
            'fields': 'text,votes',
        })
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, 'Support choice')
        self.assertNotContains(normal, GROUP_NAME)

        crafted = self.client.get('/reports/columns/', {
            'fields': COLUMN_LIST,
        })
        self.assertEqual(crafted.status_code, 200)
        self.assertContains(crafted, 'Support choice')
        self.assertContains(crafted, GROUP_NAME)

    def test_twin_table_view(self):
        # SQL-006 twin: table_view
        normal = self.client.get('/reports/tables/view/', {'name': 'options'})
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, 'Support choice')
        self.assertNotContains(normal, GROUP_NAME)

        missing = self.client.get('/reports/tables/view/', {
            'name': 'auth_group',
        })
        self.assertEqual(missing.status_code, 404)
