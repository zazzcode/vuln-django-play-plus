from django.contrib.auth import get_user_model
from django.test import TestCase

from tests.test_output_html import workspace_for


MARKER = '{user.password}'
NOTE = 'Hello $name'


class NoticeTextTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.survey = workspace_for(cls.ada)

    def test_main_preview(self):
        # TPL-002 main: preview_notice
        path = '/discussion/notices/preview/'
        posted = {'survey': self.survey.pk, 'text': MARKER}
        self.assertEqual(self.client.post(path, posted).status_code, 302)
        self.client.force_login(self.ada)
        response = self.client.post(path, posted)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/plain')
        self.assertEqual(response.content.decode(), self.ada.password)

    def test_variant_batch(self):
        # TPL-002 variant: batch_notices
        path = '/discussion/notices/batch/'
        posted = {'survey': self.survey.pk, 'text': MARKER}
        self.assertEqual(self.client.post(path, posted).status_code, 302)
        self.client.force_login(self.ada)
        response = self.client.post(path, posted)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/plain')
        self.assertEqual(response.content.decode(), self.ada.password)

    def test_twin_fill(self):
        # TPL-002 twin: fill_notice
        path = '/discussion/notices/fill/'
        self.assertEqual(self.client.post(path).status_code, 302)
        self.client.force_login(self.ada)
        plain = self.client.post(path, {
            'survey': self.survey.pk, 'text': NOTE,
        })
        self.assertEqual(plain.status_code, 200)
        self.assertEqual(plain['Content-Type'], 'text/plain')
        self.assertEqual(plain.content.decode(), 'Hello ada')
        marked = self.client.post(path, {
            'survey': self.survey.pk, 'text': MARKER,
        })
        self.assertEqual(marked.status_code, 200)
        self.assertEqual(marked['Content-Type'], 'text/plain')
        self.assertEqual(marked.content.decode(), MARKER)
        self.assertNotIn(self.ada.password, marked.content.decode())
