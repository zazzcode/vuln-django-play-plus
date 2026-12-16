from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.core.cache import cache
from django.test import TestCase

from accounts.models import Pin

PIN = '1357'
WRONG = '0000'


class PinAttemptTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        Pin.objects.create(user=cls.ada, digest=make_password(PIN))

    def setUp(self):
        cache.clear()

    def post_pin(self, path, pin, forwarded=None):
        extra = {}
        if forwarded is not None:
            extra['HTTP_X_FORWARDED_FOR'] = forwarded
        return self.client.post(path, {
            'username': 'ada',
            'pin': pin,
        }, **extra)

    def test_main_pin(self):
        # AUTH-011 main: pin_sign_in
        page = self.client.get('/accounts/pin/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        for _ in range(9):
            wrong = self.post_pin('/accounts/pin/', WRONG)
            self.assertEqual(wrong.status_code, 200)
            self.assertContains(wrong, 'That PIN is wrong')
        signed = self.post_pin('/accounts/pin/', PIN)
        self.assertRedirects(signed, '/workspaces/')
        self.assertEqual(
            int(self.client.session['_auth_user_id']), self.ada.pk,
        )

    def test_variant_counted(self):
        # AUTH-011 variant: counted_sign_in
        page = self.client.get('/accounts/pin/counted/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        for index in range(9):
            wrong = self.post_pin(
                '/accounts/pin/counted/', WRONG,
                forwarded=f'203.0.113.{index}',
            )
            self.assertEqual(wrong.status_code, 200)
            self.assertContains(wrong, 'That PIN is wrong')
        signed = self.post_pin(
            '/accounts/pin/counted/', PIN, forwarded='203.0.113.50',
        )
        self.assertRedirects(signed, '/workspaces/')
        self.assertEqual(
            int(self.client.session['_auth_user_id']), self.ada.pk,
        )

    def test_twin_limited(self):
        # AUTH-011 twin: limited_sign_in
        page = self.client.get('/accounts/pin/limited/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        opened = self.post_pin('/accounts/pin/limited/', PIN)
        self.assertRedirects(opened, '/workspaces/')
        self.client.logout()
        cache.clear()

        for index in range(5):
            wrong = self.post_pin(
                '/accounts/pin/limited/', WRONG,
                forwarded=f'203.0.113.{index}',
            )
            self.assertEqual(wrong.status_code, 200)
            self.assertContains(wrong, 'That PIN is wrong')
        for index in range(5, 9):
            later = self.post_pin(
                '/accounts/pin/limited/', WRONG,
                forwarded=f'203.0.113.{index}',
            )
            self.assertEqual(later.status_code, 429)
        tenth = self.post_pin(
            '/accounts/pin/limited/', PIN, forwarded='203.0.113.50',
        )
        self.assertEqual(tenth.status_code, 429)
        self.assertNotIn('_auth_user_id', self.client.session)
