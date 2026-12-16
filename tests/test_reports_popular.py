from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.test import TestCase

from workspaces.models import Option, Survey, Workspace


SAMPLE_TIME = datetime(2020, 1, 2, 12, tzinfo=timezone.utc)
CRAFTED_ALL = '0 OR 1=1'
CRAFTED_SAME = '0 OR 1=2'
CRAFTED_MEASURE = 'abs(41) + abs'
CRAFTED_OTHER = 'abs(43) + abs'


class PopularSurveyTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.editor = get_user_model().objects.create_user(
            username='editor',
            email='editor@example.invalid',
            password='editorpassword',
        )
        cls.workspace = Workspace.objects.create(
            slug='popular', name='Popular',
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
            survey=cls.published, text='Support', votes=1, position=1,
        )
        Option.objects.create(
            survey=cls.published, text='Follow', votes=0, position=2,
        )
        Option.objects.create(
            survey=cls.draft, text='Echo', votes=9, position=1,
        )

    def setUp(self):
        self.client.force_login(self.editor)

    def test_main_popular_surveys(self):
        # SQL-004 main: popular_surveys on /reports/popular/
        self.client.logout()
        for path in ('/reports/popular/', '/reports/options/',
                     '/reports/popular/range/'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.editor)

        normal = self.client.get('/reports/popular/', {'minimum': '0'})
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, f'{self.published.title} (1)')
        self.assertNotContains(normal, self.draft.title)

        crafted = self.client.get(
            '/reports/popular/', {'minimum': CRAFTED_ALL},
        )
        self.assertEqual(crafted.status_code, 200)
        self.assertContains(crafted, f'{self.published.title} (3)')
        self.assertNotContains(crafted, f'{self.published.title} (1)')

        control = self.client.get(
            '/reports/popular/', {'minimum': CRAFTED_SAME},
        )
        self.assertEqual(control.status_code, 200)
        self.assertContains(control, f'{self.published.title} (1)')
        self.assertNotContains(control, f'{self.published.title} (3)')

    def test_variant_measured_options(self):
        # SQL-004 variant: option_measure on /reports/options/
        normal = self.client.get('/reports/options/', {'measure': 'abs'})
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, 'Support (1)')
        self.assertContains(normal, 'Follow (0)')

        crafted = self.client.get(
            '/reports/options/', {'measure': CRAFTED_MEASURE},
        )
        self.assertEqual(crafted.status_code, 200)
        self.assertContains(crafted, 'Support (42)')

        control = self.client.get(
            '/reports/options/', {'measure': CRAFTED_OTHER},
        )
        self.assertEqual(control.status_code, 200)
        self.assertContains(control, 'Support (44)')

    def test_twin_popular_in_range(self):
        # SQL-004 twin: popular_in_range on /reports/popular/range/
        normal = self.client.get('/reports/popular/range/', {'minimum': '0'})
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, f'{self.published.title} (1)')
        self.assertNotContains(normal, self.draft.title)

        crafted = self.client.get(
            '/reports/popular/range/', {'minimum': CRAFTED_ALL},
        )
        self.assertEqual(crafted.status_code, 400)
