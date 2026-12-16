import hashlib
from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password
from django.test import TestCase

from workspaces.models import Survey, Workspace


OPENS = datetime(2020, 1, 1, tzinfo=timezone.utc)
PASSCODE = 'river-lantern'
PATHS = (
    '/accounts/passcodes/',
    '/accounts/passcodes/kiosk/',
    '/accounts/passcodes/desk/',
)


def md5_passcode(value):
    return hashlib.md5(value.encode()).hexdigest()


def kiosk_passcode(value):
    return hashlib.pbkdf2_hmac(
        'sha256', value.encode(), b'polls', 10,
    ).hex()


class SurveyPasscodeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.ben = user.objects.create_user('ben', password='benpassword')
        cls.workspace = Workspace.objects.create(name='North', slug='north')
        cls.north = Survey.objects.create(
            workspace=cls.workspace, author=cls.ada, title='North gate',
            opens_at=OPENS,
        )
        cls.south = Survey.objects.create(
            workspace=cls.workspace, author=cls.ada, title='South gate',
            opens_at=OPENS,
        )

    def post_passcode(self, path, survey):
        return self.client.post(path, {
            'survey': survey.pk,
            'passcode': PASSCODE,
        })

    def stored_pair(self, path):
        self.assertRedirects(self.post_passcode(path, self.north), path)
        self.assertRedirects(self.post_passcode(path, self.south), path)
        self.north.refresh_from_db()
        self.south.refresh_from_db()
        return self.north.passcode, self.south.passcode

    def test_main_passcode(self):
        # AUTH-001 main: store_passcode
        for path in PATHS:
            self.assertEqual(self.client.post(path).status_code, 302)

        self.client.force_login(self.ben)
        denied = self.post_passcode('/accounts/passcodes/', self.north)
        self.assertEqual(denied.status_code, 200)
        self.north.refresh_from_db()
        self.assertEqual(self.north.passcode, '')

        self.client.force_login(self.ada)
        page = self.client.get('/accounts/passcodes/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        north, south = self.stored_pair('/accounts/passcodes/')
        self.assertEqual(north, south)
        self.assertEqual(north, md5_passcode(PASSCODE))

    def test_variant_kiosk_passcode(self):
        # AUTH-001 variant: store_kiosk_passcode
        self.client.force_login(self.ada)
        north, south = self.stored_pair('/accounts/passcodes/kiosk/')
        self.assertEqual(north, south)
        self.assertEqual(north, kiosk_passcode(PASSCODE))

    def test_twin_desk_passcode(self):
        # AUTH-001 twin: store_desk_passcode
        self.client.force_login(self.ada)
        page = self.client.get('/accounts/passcodes/desk/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        north, south = self.stored_pair('/accounts/passcodes/desk/')
        self.assertNotEqual(north, south)
        self.assertNotEqual(north, PASSCODE)
        self.assertTrue(check_password(PASSCODE, north))
        self.assertTrue(check_password(PASSCODE, south))
