from django.contrib.auth import get_user_model
from django.test import TestCase

from accounts.models import Profile


OTHER = 'https://other.test'
PARTNER = 'https://x-partner.test.other.test'


class FeedOriginTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        Profile.objects.create(user=cls.ada, display_name='Ada')

    def setUp(self):
        self.client.force_login(self.ada)

    def origin(self, path, value):
        return self.client.get(path, HTTP_ORIGIN=value)

    def test_main_feed(self):
        # CONF-003 main: FeedOriginMiddleware
        path = '/integrations/feed/'
        self.client.logout()
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        allowed = self.origin(path, OTHER)
        self.assertEqual(allowed.status_code, 200)
        self.assertEqual(allowed['Access-Control-Allow-Origin'], OTHER)
        self.assertEqual(
            allowed['Access-Control-Allow-Credentials'], 'true',
        )

    def test_variant_partner(self):
        # CONF-003 variant: allow_partner
        path = '/integrations/feed/partners/'
        allowed = self.origin(path, PARTNER)
        self.assertEqual(allowed.status_code, 200)
        self.assertEqual(allowed['Access-Control-Allow-Origin'], PARTNER)
        self.assertEqual(
            allowed['Access-Control-Allow-Credentials'], 'true',
        )
        blocked = self.origin(path, OTHER)
        self.assertNotEqual(
            blocked.get('Access-Control-Allow-Origin'), OTHER,
        )

    def test_twin_known(self):
        # CONF-003 twin: allow_known
        path = '/integrations/feed/known/'
        known = self.origin(path, 'https://partner.test')
        self.assertEqual(known.status_code, 200)
        self.assertEqual(
            known['Access-Control-Allow-Origin'], 'https://partner.test',
        )
        self.assertIn('Origin', known['Vary'])
        for value in (OTHER, PARTNER):
            blocked = self.origin(path, value)
            self.assertNotEqual(
                blocked.get('Access-Control-Allow-Origin'), value,
            )
            self.assertIn('Origin', blocked['Vary'])
