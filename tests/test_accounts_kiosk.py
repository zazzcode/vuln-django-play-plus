import json
import re

from django.contrib.auth import get_user_model
from django.test import TestCase


WRONG = 'wrong-path'


def page_signature(response):
    text = response.content.decode()
    text = re.sub(
        r'name="csrfmiddlewaretoken" value="[^"]*"',
        'name="csrfmiddlewaretoken" value="token"',
        text,
    )
    return response.status_code, text


class KioskSignInTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')

    def post_kiosk(self, path, username, password):
        return self.client.post(path, {
            'username': username,
            'password': password,
        })

    def test_main_kiosk(self):
        # AUTH-004 main: kiosk_sign_in
        page = self.client.get('/accounts/kiosk/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        unknown = self.post_kiosk(
            '/accounts/kiosk/', 'nobody', WRONG,
        )
        wrong = self.post_kiosk('/accounts/kiosk/', 'ada', WRONG)
        self.assertNotEqual(
            page_signature(unknown), page_signature(wrong),
        )
        self.assertContains(unknown, 'No account uses this name')
        self.assertContains(wrong, 'That password is wrong')

        signed_in = self.post_kiosk(
            '/accounts/kiosk/', 'ada', 'adapassword',
        )
        self.assertRedirects(signed_in, '/workspaces/')
        self.assertEqual(
            int(self.client.session['_auth_user_id']), self.ada.pk,
        )

        self.client.logout()
        user = get_user_model()
        user.objects.create_user(
            'inactive', password='inactivepassword', is_active=False,
        )
        blocked = self.post_kiosk(
            '/accounts/kiosk/', 'inactive', 'inactivepassword',
        )
        self.assertEqual(blocked.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_variant_sign_in(self):
        # AUTH-004 variant: SignInView
        unknown = self.client.post(
            '/api/sign-in/',
            data=json.dumps({
                'username': 'nobody',
                'password': WRONG,
            }),
            content_type='application/json',
        )
        wrong = self.client.post(
            '/api/sign-in/',
            data=json.dumps({
                'username': 'ada',
                'password': WRONG,
            }),
            content_type='application/json',
        )
        self.assertNotEqual(
            (unknown.status_code, unknown.content),
            (wrong.status_code, wrong.content),
        )
        self.assertEqual(unknown.status_code, 404)
        self.assertEqual(wrong.status_code, 401)

        signed_in = self.client.post(
            '/api/sign-in/',
            data=json.dumps({
                'username': 'ada',
                'password': 'adapassword',
            }),
            content_type='application/json',
        )
        self.assertEqual(signed_in.status_code, 200)
        self.assertEqual(signed_in.json()['username'], 'ada')
        self.assertEqual(
            int(self.client.session['_auth_user_id']), self.ada.pk,
        )

    def test_twin_desk(self):
        # AUTH-004 twin: desk_sign_in
        page = self.client.get('/accounts/desk/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        unknown = self.post_kiosk('/accounts/desk/', 'nobody', WRONG)
        wrong = self.post_kiosk('/accounts/desk/', 'ada', WRONG)
        self.assertEqual(page_signature(unknown), page_signature(wrong))
        self.assertContains(unknown, 'The name or password is wrong')
        self.assertNotContains(unknown, 'No account uses this name')

        signed_in = self.post_kiosk(
            '/accounts/desk/', 'ada', 'adapassword',
        )
        self.assertRedirects(signed_in, '/workspaces/')
        self.assertEqual(
            int(self.client.session['_auth_user_id']), self.ada.pk,
        )
