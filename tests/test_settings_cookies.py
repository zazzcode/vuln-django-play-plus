from django.contrib.auth import get_user_model
from django.test import TestCase

from accounts.models import Profile


class CookieAttributeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        Profile.objects.create(user=cls.ada, display_name='Ada')

    def setUp(self):
        self.client.force_login(self.ada)

    def flags(self, response, name='integration_key'):
        cookie = response.cookies[name]
        return cookie['httponly'], cookie['secure'], cookie['samesite']

    def test_main_remember(self):
        # CONF-001 main: remember_key
        path = '/integrations/keys/remember/'
        self.client.logout()
        self.assertEqual(self.client.post(path).status_code, 302)
        self.client.force_login(self.ada)
        saved = self.client.post(path, {'value': 'weekday'})
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.cookies['integration_key'].value, 'weekday')
        httponly, secure, samesite = self.flags(saved)
        self.assertFalse(httponly)
        self.assertFalse(secure)
        self.assertFalse(samesite)

    def test_variant_keep(self):
        # CONF-001 variant: keep_key
        path = '/integrations/keys/keep/'
        saved = self.client.post(path, {'value': 'weekday'})
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.cookies['integration_key'].value, 'weekday')
        httponly, secure, samesite = self.flags(saved)
        self.assertFalse(httponly)
        self.assertFalse(secure)
        self.assertFalse(samesite)

    def test_twin_store(self):
        # CONF-001 twin: store_key
        path = '/integrations/keys/store/'
        saved = self.client.post(path, {'value': 'weekday', 'theme': 'plain'})
        self.assertEqual(saved.status_code, 200)
        httponly, secure, samesite = self.flags(saved)
        self.assertTrue(httponly)
        self.assertTrue(secure)
        self.assertEqual(samesite, 'Lax')
        theme_httponly, theme_secure, theme_samesite = self.flags(
            saved, 'theme',
        )
        self.assertEqual(saved.cookies['theme'].value, 'plain')
        self.assertFalse(theme_httponly)
        self.assertFalse(theme_secure)
        self.assertFalse(theme_samesite)
