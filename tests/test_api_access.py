import base64
import json

from django.contrib.auth import get_user_model
from django.core import signing
from django.test import TestCase

from api.authentication import ACCESS_SALT


def forged_token(user):
    raw = json.dumps({'id': user.pk}).encode()
    return base64.b64encode(raw).decode()


class AccessTokenTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')

    def fetch(self, path, token):
        return self.client.get(
            path, HTTP_AUTHORIZATION=f'Bearer {token}',
        )

    def test_main_plain(self):
        # AUTH-012 main: PlainTokenAuthentication
        response = self.fetch('/api/me/', forged_token(self.ada))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['username'], 'ada')

    def test_variant_compact(self):
        # AUTH-012 variant: CompactTokenAuthentication
        response = self.fetch('/api/me/compact/', forged_token(self.ada))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['username'], 'ada')

    def test_twin_signed(self):
        # AUTH-012 twin: SignedTokenAuthentication
        rejected = self.fetch('/api/me/signed/', forged_token(self.ada))
        self.assertEqual(rejected.status_code, 401)

        signed = signing.dumps({'id': self.ada.pk}, salt=ACCESS_SALT)
        opened = self.fetch('/api/me/signed/', signed)
        self.assertEqual(opened.status_code, 200)
        self.assertEqual(opened.json()['username'], 'ada')
