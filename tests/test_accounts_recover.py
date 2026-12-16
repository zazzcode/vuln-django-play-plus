import re

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase


def page_signature(response):
    text = response.content.decode()
    text = re.sub(
        r'name="csrfmiddlewaretoken" value="[^"]*"',
        'name="csrfmiddlewaretoken" value="token"',
        text,
    )
    return response.status_code, text


class RecoveryAnswerTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user(
            'ada', email='ada@example.invalid', password='adapassword',
        )

    def post_address(self, path, email):
        return self.client.post(path, {'email': email})

    def test_main_recover(self):
        # AUTH-005 main: request_recovery
        page = self.client.get('/accounts/recover/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        known = self.post_address(
            '/accounts/recover/', 'ada@example.invalid',
        )
        unknown = self.post_address(
            '/accounts/recover/', 'nobody@example.invalid',
        )
        self.assertNotEqual(page_signature(known), page_signature(unknown))
        self.assertContains(unknown, 'No account uses this address')
        self.assertContains(known, 'Check your inbox')
        self.assertNotContains(known, 'No account uses this address')

    def test_variant_name(self):
        # AUTH-005 variant: name_available
        known = self.client.get('/accounts/names/', {'name': 'ada'})
        unknown = self.client.get('/accounts/names/', {'name': 'nobody'})
        self.assertEqual(known.status_code, 200)
        self.assertEqual(unknown.status_code, 200)
        self.assertNotEqual(known.content, unknown.content)
        self.assertEqual(known.json(), {
            'taken': True,
            'address': 'ada@example.invalid',
        })
        self.assertEqual(unknown.json(), {'taken': False})

    def test_twin_start(self):
        # AUTH-005 twin: start_recovery
        page = self.client.get('/accounts/recover/start/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        mail.outbox.clear()
        unknown = self.post_address(
            '/accounts/recover/start/', 'nobody@example.invalid',
        )
        known = self.post_address(
            '/accounts/recover/start/', 'ada@example.invalid',
        )
        self.assertEqual(page_signature(known), page_signature(unknown))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['ada@example.invalid'])
