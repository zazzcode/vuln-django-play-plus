import hashlib
import hmac
import json
import os

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.utils import timezone

from accounts.models import Profile
from workspaces.models import Survey, Workspace


HOOK_KEY = 'desk-service-sample'
BODY = b'{"event":"ping"}'


def signature(body, key=HOOK_KEY):
    return hmac.new(key.encode(), body, hashlib.sha256).hexdigest()


class ContactFormTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.profile = Profile.objects.create(user=cls.ada, display_name='Ada')

    def open_client(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.ada)
        return client

    def test_main_contact(self):
        # CONF-004 main: change_contact
        path = '/integrations/contact/'
        client = self.open_client()
        client.logout()
        self.assertEqual(client.post(path).status_code, 302)
        client.force_login(self.ada)
        saved = client.post(path, {'address': '555-0100'})
        self.assertEqual(saved.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.phone, '555-0100')

    def test_variant_panel(self):
        # CONF-004 variant: PanelSessionAuthentication.enforce_csrf
        path = '/api/contact/'
        client = self.open_client()
        saved = client.post(
            path,
            data='{"address": "555-0199"}',
            content_type='application/json',
        )
        self.assertEqual(saved.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.phone, '555-0199')

    def test_contact_without_profile(self):
        user = get_user_model()
        bea = user.objects.create_user('bea', password='beapassword')
        client = Client(enforce_csrf_checks=True)
        client.force_login(bea)
        page = client.get('/integrations/contact/form/')
        self.assertEqual(page.status_code, 200)
        saved = client.post('/integrations/contact/', {'address': '555-0142'})
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(Profile.objects.get(user=bea).phone, '555-0142')
        updated = client.post(
            '/api/contact/',
            data=json.dumps({'address': '555-0143'}),
            content_type='application/json',
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(Profile.objects.get(user=bea).phone, '555-0143')

    def test_long_address_is_refused(self):
        client = self.open_client()
        long_address = '5' * 33
        saved = client.post(
            '/integrations/contact/', {'address': long_address},
        )
        self.assertEqual(saved.status_code, 400)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.phone, '')
        updated = client.post(
            '/api/contact/',
            data=json.dumps({'address': long_address}),
            content_type='application/json',
        )
        self.assertEqual(updated.status_code, 400)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.phone, '')

    def test_twin_hook(self):
        # CONF-004 twin: receive_hook
        path = '/integrations/hooks/receive/'
        previous = os.environ.get('SERVICE_KEY')
        os.environ['SERVICE_KEY'] = HOOK_KEY
        self.addCleanup(self._restore_key, previous)
        missing = self.client.post(
            path, data=BODY, content_type='application/json',
        )
        self.assertEqual(missing.status_code, 400)
        wrong = self.client.post(
            path,
            data=BODY,
            content_type='application/json',
            HTTP_X_SIGNATURE='0' * 64,
        )
        self.assertEqual(wrong.status_code, 400)
        accepted = self.client.post(
            path,
            data=BODY,
            content_type='application/json',
            HTTP_X_SIGNATURE=signature(BODY),
        )
        self.assertEqual(accepted.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.phone, '')

    @staticmethod
    def _restore_key(previous):
        if previous is None:
            os.environ.pop('SERVICE_KEY', None)
        else:
            os.environ['SERVICE_KEY'] = previous


class FramePageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.profile = Profile.objects.create(user=cls.ada, display_name='Ada')
        workspace = Workspace.objects.create(name='North', slug='north')
        cls.survey = Survey.objects.create(
            workspace=workspace,
            author=cls.ada,
            title='Week',
            opens_at=timezone.now(),
        )

    def setUp(self):
        self.client.force_login(self.ada)

    def test_main_form(self):
        # CONF-006 main: contact_form
        path = '/integrations/contact/form/'
        self.client.logout()
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        page = self.client.get(path)
        self.assertEqual(page.status_code, 200)
        self.assertNotIn('X-Frame-Options', page)
        self.assertContains(page, '<form')
        saved = self.client.post(
            '/integrations/contact/', {'address': '555-0100'},
        )
        self.assertEqual(saved.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.phone, '555-0100')

    def test_variant_consent(self):
        # CONF-006 variant: FrameMiddleware
        page = self.client.get('/integrations/consent/')
        self.assertEqual(page.status_code, 200)
        self.assertNotIn('X-Frame-Options', page)
        self.assertContains(page, '<form')

    def test_twin_embed(self):
        # CONF-006 twin: embedded_result
        self.client.logout()
        page = self.client.get(f'/integrations/embed/{self.survey.pk}/')
        self.assertEqual(page.status_code, 200)
        self.assertNotIn('X-Frame-Options', page)
        self.assertNotContains(page, '<form')
        self.assertContains(page, 'Week')
        self.assertNotIn('sessionid', page.cookies)
