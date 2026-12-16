from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.test import TestCase

from reports.models import Bookmark, SavedView
from workspaces.models import Survey, Workspace


SAMPLE_TIME = datetime(2020, 1, 2, 12, tzinfo=timezone.utc)
MATCH_ALL = "' OR '1'='1"
MATCH_NONE = "' OR '1'='2"
PUBLISHED = 'Published Survey'
SECOND = 'Second Survey'


class SavedViewTests(TestCase):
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
        )
        cls.second = Survey.objects.create(
            workspace=cls.workspace,
            author=cls.editor,
            title=SECOND,
            is_draft=True,
            opens_at=SAMPLE_TIME,
        )

    def setUp(self):
        self.client.force_login(self.editor)

    def test_main_saved_condition(self):
        # SQL-007 main: run_saved_view
        self.client.logout()
        for path in ('/reports/saved/', '/reports/saved/1/run/',
                     '/reports/bookmarks/', '/reports/bookmarks/1/run/'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.editor)

        normal = self.client.post('/reports/saved/', {
            'name': 'titled', 'condition': PUBLISHED,
        })
        self.assertEqual(normal.status_code, 302)
        saved = SavedView.objects.get(condition=PUBLISHED)
        run = self.client.get(f'/reports/saved/{saved.pk}/run/')
        self.assertContains(run, PUBLISHED)
        self.assertNotContains(run, SECOND)

        self.client.post('/reports/saved/', {
            'name': 'open listing', 'condition': MATCH_ALL,
        })
        saved = SavedView.objects.get(condition=MATCH_ALL)
        run = self.client.get(f'/reports/saved/{saved.pk}/run/')
        self.assertContains(run, PUBLISHED)
        self.assertContains(run, SECOND)

        self.client.post('/reports/saved/', {
            'name': 'closed listing', 'condition': MATCH_NONE,
        })
        saved = SavedView.objects.get(condition=MATCH_NONE)
        run = self.client.get(f'/reports/saved/{saved.pk}/run/')
        self.assertNotContains(run, PUBLISHED)
        self.assertNotContains(run, SECOND)

    def test_variant_saved_count(self):
        # SQL-007 variant: refresh_saved_count
        self.client.post('/reports/saved/', {
            'name': PUBLISHED, 'condition': PUBLISHED,
        })
        saved = SavedView.objects.get(name=PUBLISHED)
        saved.refresh_from_db()
        self.assertEqual(saved.row_count, 1)

        self.client.post('/reports/saved/', {
            'name': MATCH_ALL, 'condition': PUBLISHED,
        })
        saved = SavedView.objects.get(name=MATCH_ALL)
        saved.refresh_from_db()
        self.assertEqual(saved.row_count, 2)

        self.client.post('/reports/saved/', {
            'name': MATCH_NONE, 'condition': PUBLISHED,
        })
        saved = SavedView.objects.get(name=MATCH_NONE)
        saved.refresh_from_db()
        self.assertEqual(saved.row_count, 0)

    def test_twin_bookmark(self):
        # SQL-007 twin: run_bookmark
        normal = self.client.post('/reports/bookmarks/', {
            'name': 'titled', 'field': 'title', 'value': PUBLISHED,
        })
        self.assertEqual(normal.status_code, 302)
        bookmark = Bookmark.objects.get(value=PUBLISHED)
        run = self.client.get(f'/reports/bookmarks/{bookmark.pk}/run/')
        self.assertContains(run, PUBLISHED)
        self.assertNotContains(run, SECOND)

        self.client.post('/reports/bookmarks/', {
            'name': 'open listing', 'field': 'title', 'value': MATCH_ALL,
        })
        bookmark = Bookmark.objects.get(value=MATCH_ALL)
        run = self.client.get(f'/reports/bookmarks/{bookmark.pk}/run/')
        self.assertEqual(run.status_code, 200)
        self.assertNotContains(run, PUBLISHED)
        self.assertNotContains(run, SECOND)
