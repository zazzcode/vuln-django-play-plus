from django.contrib.auth import get_user_model
from django.test import TestCase

from tests.test_output_html import workspace_for


PHRASE = '{{ user.password }}'
NOTE = 'See you Saturday'


class InvitationTextTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.survey = workspace_for(cls.ada)

    def test_main_preview(self):
        # TPL-001 main: preview_invitation
        path = '/discussion/invitations/preview/'
        posted = {'survey': self.survey.pk, 'body': PHRASE}
        self.assertEqual(self.client.post(path, posted).status_code, 302)
        self.client.force_login(self.ada)
        response = self.client.post(path, posted)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.decode(), self.ada.password)

    def test_variant_subject(self):
        # TPL-001 variant: render_subject
        path = '/discussion/invitations/subject/'
        posted = {'survey': self.survey.pk, 'subject': PHRASE}
        self.assertEqual(self.client.post(path, posted).status_code, 302)
        self.client.force_login(self.ada)
        response = self.client.post(path, posted)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.content.decode(), 'Hello ' + self.ada.password,
        )

    def test_twin_compose(self):
        # TPL-001 twin: compose_invitation
        path = '/discussion/invitations/compose/'
        self.assertEqual(self.client.post(path).status_code, 302)
        self.client.force_login(self.ada)
        plain = self.client.post(path, {
            'survey': self.survey.pk, 'body': NOTE,
        })
        self.assertEqual(plain.status_code, 200)
        text = plain.content.decode()
        self.assertIn('Hello ada', text)
        self.assertIn(NOTE, text)
        marked = self.client.post(path, {
            'survey': self.survey.pk, 'body': PHRASE,
        })
        self.assertEqual(marked.status_code, 200)
        body = marked.content.decode()
        self.assertIn(PHRASE, body)
        self.assertNotIn(self.ada.password, body)
