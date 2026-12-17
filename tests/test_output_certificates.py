from django.contrib.auth import get_user_model
from django.test import TestCase

from discussion.models import CertificateLayout
from tests.test_output_html import workspace_for


EXPR = '{{ 6*7 }}'
NAME = 'Ada'
MARKUP = '<i>Ada</i>'


class CertificateTextTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.survey = workspace_for(cls.ada)

    def test_main_preview(self):
        # TPL-003 main: preview_certificate
        path = '/discussion/certificates/preview/'
        posted = {
            'survey': self.survey.pk, 'layout': EXPR, 'name': NAME,
        }
        self.assertEqual(self.client.post(path, posted).status_code, 302)
        self.client.force_login(self.ada)
        response = self.client.post(path, posted)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.decode(), '42')

    def test_variant_stored(self):
        # TPL-003 variant: StoredCertificate.get_context_data
        path = '/discussion/certificates/stored/'
        CertificateLayout.objects.create(survey=self.survey, body=EXPR)
        posted = {'survey': self.survey.pk, 'name': NAME}
        self.assertEqual(self.client.post(path, posted).status_code, 302)
        self.client.force_login(self.ada)
        response = self.client.post(path, posted)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<p>42</p>')
        self.assertNotContains(response, EXPR)

    def test_twin_print(self):
        # TPL-003 twin: print_certificate
        path = '/discussion/certificates/print/'
        self.assertEqual(self.client.post(path).status_code, 302)
        self.client.force_login(self.ada)
        plain = self.client.post(path, {
            'survey': self.survey.pk, 'layout': 'standard', 'name': NAME,
        })
        self.assertEqual(plain.status_code, 200)
        self.assertEqual(plain.content.decode(), 'Certificate for Ada')
        marked = self.client.post(path, {
            'survey': self.survey.pk, 'layout': EXPR, 'name': EXPR,
        })
        self.assertEqual(marked.status_code, 200)
        text = marked.content.decode()
        self.assertIn(EXPR, text)
        self.assertNotIn('42', text)
        escaped = self.client.post(path, {
            'survey': self.survey.pk, 'layout': 'standard', 'name': MARKUP,
        })
        self.assertEqual(escaped.status_code, 200)
        page = escaped.content.decode()
        self.assertIn('&lt;i&gt;Ada&lt;/i&gt;', page)
        self.assertNotIn(MARKUP, page)
