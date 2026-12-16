from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings


class RecoveryMailTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user(
            'ada', email='ada@example.invalid', password='adapassword',
        )

    def link_for(self, path, host, forwarded=None):
        mail.outbox.clear()
        extra = {}
        if forwarded is not None:
            extra['HTTP_X_FORWARDED_HOST'] = forwarded
        response = self.client.post(
            path, {'email': 'ada@example.invalid'}, HTTP_HOST=host, **extra,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        return mail.outbox[0].body

    def test_main_mail(self):
        # AUTH-007 main: mail_link
        page = self.client.get('/accounts/recover/mail/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        ordinary = self.link_for('/accounts/recover/mail/', 'testserver')
        shifted = self.link_for('/accounts/recover/mail/', 'other.test')
        self.assertIn('http://testserver/', ordinary)
        self.assertIn('http://other.test/', shifted)
        self.assertNotEqual(ordinary, shifted)

    def test_variant_proxy(self):
        # AUTH-007 variant: public_origin
        ordinary = self.link_for(
            '/accounts/recover/mail/proxy/', 'testserver',
        )
        shifted = self.link_for(
            '/accounts/recover/mail/proxy/', 'other.test',
        )
        forwarded = self.link_for(
            '/accounts/recover/mail/proxy/', 'testserver', 'forwarded.test',
        )
        self.assertIn('http://testserver/', ordinary)
        self.assertIn('http://other.test/', shifted)
        self.assertNotEqual(ordinary, shifted)
        self.assertIn('http://forwarded.test/', forwarded)
        self.assertNotIn('testserver', forwarded)

    @override_settings(PUBLIC_BASE_URL='http://desk.example')
    def test_twin_fixed(self):
        # AUTH-007 twin: site_link
        page = self.client.get('/accounts/recover/mail/fixed/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        ordinary = self.link_for(
            '/accounts/recover/mail/fixed/', 'testserver',
        )
        shifted = self.link_for(
            '/accounts/recover/mail/fixed/', 'other.test', 'forwarded.test',
        )
        self.assertEqual(ordinary, shifted)
        self.assertIn('http://desk.example/', shifted)
        self.assertNotIn('other.test', shifted)
        self.assertNotIn('forwarded.test', shifted)
        self.assertNotIn('testserver', shifted)
