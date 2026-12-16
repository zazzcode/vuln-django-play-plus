from django.contrib.auth import get_user_model
from django.test import TestCase

from accounts.models import AccessToken


SECRET = 'amber-ticket'
OTHER = 'other-ticket'
PATHS = (
    '/accounts/tokens/check/',
    '/accounts/tokens/device/',
    '/accounts/tokens/verify/',
)


class TokenCheckTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.ben = user.objects.create_user('ben', password='benpassword')
        AccessToken.objects.create(
            user=cls.ada, name='badge', value=SECRET,
        )

    def post_token(self, path, token):
        return self.client.post(path, {'name': 'badge', 'token': token})

    def assert_answers(self, path):
        yes = self.post_token(path, SECRET)
        no = self.post_token(path, OTHER)
        self.assertContains(yes, '<p id="outcome">yes</p>', html=True)
        self.assertContains(no, '<p id="outcome">no</p>', html=True)

    def test_main_check(self):
        # AUTH-003 main: token_matches
        for path in PATHS:
            self.assertEqual(self.client.post(path).status_code, 302)

        self.client.force_login(self.ben)
        denied = self.post_token('/accounts/tokens/check/', SECRET)
        self.assertEqual(denied.status_code, 404)

        self.client.force_login(self.ada)
        page = self.client.get('/accounts/tokens/check/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        self.assert_answers('/accounts/tokens/check/')

    def test_variant_device(self):
        # AUTH-003 variant: digest_matches
        self.client.force_login(self.ada)
        self.assert_answers('/accounts/tokens/device/')

    def test_twin_verify(self):
        # AUTH-003 twin: token_verified
        self.client.force_login(self.ada)
        page = self.client.get('/accounts/tokens/verify/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        self.assert_answers('/accounts/tokens/verify/')
