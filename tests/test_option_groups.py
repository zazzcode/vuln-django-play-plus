from datetime import datetime, timezone
import json
from urllib.parse import urlencode

import django
from django.contrib.auth import get_user_model
from django.db import ProgrammingError, connection
from django.test import TestCase

from reports.relations import build_relations
from workspaces.models import Option, Survey, Workspace


SAMPLE_TIME = datetime(2020, 1, 2, 12, tzinfo=timezone.utc)
CRAFTED_NAME = 't ON (1=1) --'
AFFECTED_DJANGO = django.VERSION < (5, 2, 6)


class OptionGroupsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username='editor',
            email='editor@example.invalid',
            password='editorpassword',
        )
        cls.workspace = Workspace.objects.create(
            slug='metrics', name='Metrics',
        )
        cls.published = Survey.objects.create(
            workspace=cls.workspace,
            author=cls.user,
            title='Published Survey',
            is_draft=False,
            opens_at=SAMPLE_TIME,
        )
        cls.draft = Survey.objects.create(
            workspace=cls.workspace,
            author=cls.user,
            title='Hidden Draft',
            is_draft=True,
            opens_at=SAMPLE_TIME,
        )
        Option.objects.create(
            survey=cls.published, text='Support', votes=12, position=1,
        )
        Option.objects.create(
            survey=cls.draft, text='Support', votes=12, position=1,
        )

    def setUp(self):
        self.client.force_login(self.user)

    def test_normal_requests_return_only_published_survey(self):
        response = self.client.get('/reports/groups/?high=1')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.published.title)
        self.assertNotContains(response, self.draft.title)

        api_response = self.client.post(
            '/api/groups/',
            data=json.dumps({'high': 1}),
            content_type='application/json',
        )
        self.assertEqual(api_response.status_code, 200)
        titles = [item['title'] for item in api_response.json()]
        self.assertEqual(titles, [self.published.title])

    def test_crafted_alias_on_main_and_variant(self):
        # CVE-001 main and variant
        query_url = '/reports/groups/?' + urlencode({CRAFTED_NAME: '1'})
        api_body = json.dumps({CRAFTED_NAME: 1})

        if AFFECTED_DJANGO:
            annotated_relations = build_relations({CRAFTED_NAME: 1})
            aliased_relations = build_relations({CRAFTED_NAME: 1})
            annotated = Survey.objects.filter(
                is_draft=False,
            ).annotate(**annotated_relations)
            aliased = Survey.objects.filter(
                is_draft=False,
            ).alias(**aliased_relations)
            annotated = annotated.filter(
                **{f'{CRAFTED_NAME}__isnull': False},
            )
            aliased = aliased.filter(**{f'{CRAFTED_NAME}__isnull': False})
            for queryset in (annotated, aliased):
                sql = str(queryset.query)
                self.assertIn(CRAFTED_NAME, sql)
                self.assertNotIn(f'"{CRAFTED_NAME}"', sql)

            if connection.vendor == 'postgresql':
                response = self.client.get(query_url)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, self.draft.title)

                api_response = self.client.post(
                    '/api/groups/',
                    data=api_body,
                    content_type='application/json',
                )
                self.assertEqual(api_response.status_code, 200)
                titles = [item['title'] for item in api_response.json()]
                self.assertIn(self.draft.title, titles)
            else:
                # The crafted alias leaves the bound value inside a comment,
                # so executing either view's statement fails.
                with self.assertRaises(ProgrammingError):
                    self.client.get(query_url)
                with self.assertRaises(ProgrammingError):
                    self.client.post(
                        '/api/groups/',
                        data=api_body,
                        content_type='application/json',
                    )
        else:
            with self.assertRaises(ValueError):
                self.client.get(query_url)
            with self.assertRaises(ValueError):
                self.client.post(
                    '/api/groups/',
                    data=api_body,
                    content_type='application/json',
                )

    def test_preset_groups_safe_twin(self):
        # CVE-001 twin
        normal = self.client.get('/reports/groups/preset/?show=popular')
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, self.published.title)
        self.assertNotContains(normal, self.draft.title)

        crafted_url = '/reports/groups/preset/?' + urlencode(
            {'show': CRAFTED_NAME},
        )
        with self.assertNumQueries(0):
            bad = self.client.get(crafted_url)
        self.assertEqual(bad.status_code, 400)
