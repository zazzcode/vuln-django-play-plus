import csv
import io

from django.contrib.auth import get_user_model
from django.test import TestCase

from discussion.models import Comment
from tests.test_output_html import OPENED, workspace_for


FORMULA = '=1+1'
PLAIN = 'Saturday mornings'
PREFIXED = ("=1+1", '+1', '-1', '@sum', '\t1', '\r1')


def table(response):
    if response.streaming:
        raw = b''.join(response.streaming_content)
    else:
        raw = response.content
    return list(csv.reader(io.StringIO(raw.decode())))


def body_cells(rows, username):
    return [
        row[1] for row in rows
        if len(row) >= 2 and row[0] == username
    ]


class CommentExportTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.survey = workspace_for(cls.ada)

    def setUp(self):
        for body in (PLAIN, '', *PREFIXED):
            Comment.objects.create(
                survey=self.survey, author=self.ada, body=body,
                created_at=OPENED,
            )

    def cells(self, response):
        return body_cells(table(response), self.ada.username)

    def test_main_export(self):
        # OUT-001 main: export_comments
        path = f'/discussion/{self.survey.pk}/export.csv'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        cells = self.cells(response)
        self.assertIn(PLAIN, cells)
        formula = [cell for cell in cells if FORMULA in cell]
        self.assertEqual(formula, [FORMULA])
        self.assertTrue(formula[0].startswith('='))
        self.assertEqual(sorted(cells), sorted((PLAIN, '', *PREFIXED)))

    def test_variant_stream(self):
        # OUT-001 variant: stream_comments
        path = f'/discussion/{self.survey.pk}/stream.csv'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.streaming)
        cells = self.cells(response)
        formula = [cell for cell in cells if FORMULA in cell]
        self.assertEqual(formula, [FORMULA])
        self.assertTrue(formula[0].startswith('='))
        self.assertEqual(sorted(cells), sorted((PLAIN, '', *PREFIXED)))

    def test_twin_table(self):
        # OUT-001 twin: table_comments
        path = f'/discussion/{self.survey.pk}/table.csv'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        cells = self.cells(response)
        self.assertIn(PLAIN, cells)
        formula = [cell for cell in cells if FORMULA in cell]
        self.assertEqual(formula, ["'" + FORMULA])
        self.assertTrue(formula[0].startswith("'"))
        self.assertEqual(
            sorted(cells),
            sorted((PLAIN, '', *("'" + body for body in PREFIXED))),
        )
