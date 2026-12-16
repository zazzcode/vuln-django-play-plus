import json
from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.test import TestCase

from reports.models import BallotCode
from workspaces.models import Survey, Workspace


SAMPLE_TIME = datetime(2020, 1, 2, 12, tzinfo=timezone.utc)
CODE = 'season-pass'


class BallotCodeTests(TestCase):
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
        BallotCode.objects.create(survey=cls.survey, code=CODE)

    def setUp(self):
        self.client.force_login(self.editor)

    def post_json(self, path, payload):
        return self.client.post(
            path,
            data=json.dumps(payload),
            content_type='application/json',
        )

    def test_main_redeem_code(self):
        # ORM-003 main: redeem_code
        self.client.logout()
        for path in ('/reports/codes/redeem/', '/reports/codes/check/',
                     '/reports/codes/use/'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.editor)

        normal = self.post_json('/reports/codes/redeem/', {'code': CODE})
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, CODE)
        self.assertIsNotNone(BallotCode.objects.get(code=CODE).used_at)

        opened = self.post_json('/reports/codes/redeem/', {
            'code__startswith': '',
        })
        self.assertEqual(opened.status_code, 200)
        self.assertContains(opened, CODE)

        missed = self.post_json('/reports/codes/redeem/', {
            'code__startswith': 'zzz-no',
        })
        self.assertEqual(missed.status_code, 404)

    def test_variant_check_code(self):
        # ORM-003 variant: with_code
        opened = self.post_json('/reports/codes/check/', {
            'code__startswith': '',
        })
        self.assertEqual(opened.status_code, 200)
        self.assertContains(opened, CODE)

        missed = self.post_json('/reports/codes/check/', {
            'code__startswith': 'zzz-no',
        })
        self.assertEqual(missed.status_code, 404)

        BallotCode.objects.filter(code=CODE).update(used_at=None)
        preview = self.client.get('/reports/codes/check/')
        self.assertEqual(preview.status_code, 200)
        self.assertIsNone(BallotCode.objects.get(code=CODE).used_at)

    def test_twin_use_code(self):
        # ORM-003 twin: use_code
        normal = self.post_json('/reports/codes/use/', {'code': CODE})
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, CODE)

        opened = self.post_json('/reports/codes/use/', {
            'code__startswith': '',
        })
        self.assertEqual(opened.status_code, 404)

        missed = self.post_json('/reports/codes/use/', {'code': 'zzz-no'})
        self.assertEqual(missed.status_code, 404)
