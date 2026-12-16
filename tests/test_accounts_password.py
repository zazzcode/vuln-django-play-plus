from django.contrib.auth import authenticate, get_user_model
from django.test import TestCase

from accounts.models import RecoveryRequest


NEW = 'maple-bridge'
CODE = 'ben-letter'


class RecoveryPasswordTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.ben = user.objects.create_user('ben', password='benpassword')
        RecoveryRequest.objects.create(user=cls.ben, code=CODE)

    def assert_ada_changed(self):
        self.assertIsNotNone(authenticate(username='ada', password=NEW))
        self.assertIsNone(
            authenticate(username='ada', password='adapassword'),
        )
        self.assertIsNotNone(
            authenticate(username='ben', password='benpassword'),
        )
        self.assertIsNone(authenticate(username='ben', password=NEW))

    def test_main_password(self):
        # AUTH-009 main: set_password_for
        page = self.client.get('/accounts/recover/password/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        response = self.client.post('/accounts/recover/password/', {
            'code': CODE,
            'user': 'ada',
            'password': NEW,
        })
        self.assertContains(response, 'The password is saved')
        self.assert_ada_changed()

    def test_variant_step_two(self):
        # AUTH-009 variant: step_two
        remembered = self.client.post('/accounts/recover/step-two/', {
            'user': 'ada',
        })
        self.assertContains(remembered, 'Enter the code')
        self.assertEqual(self.client.session['recover_user'], 'ada')
        response = self.client.post('/accounts/recover/step-two/', {
            'code': CODE,
            'password': NEW,
        })
        self.assertContains(response, 'The password is saved')
        self.assert_ada_changed()

    def test_twin_new_password(self):
        # AUTH-009 twin: set_own_password
        page = self.client.get('/accounts/recover/new-password/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        response = self.client.post('/accounts/recover/new-password/', {
            'code': CODE,
            'user': 'ada',
            'password': NEW,
        })
        self.assertContains(response, 'The password is saved')
        self.assertIsNotNone(authenticate(username='ben', password=NEW))
        self.assertIsNone(
            authenticate(username='ben', password='benpassword'),
        )
        self.assertIsNotNone(
            authenticate(username='ada', password='adapassword'),
        )
        self.assertIsNone(authenticate(username='ada', password=NEW))

        RecoveryRequest.objects.create(user=self.ben, code='ben-normal')
        normal = self.client.post('/accounts/recover/new-password/', {
            'code': 'ben-normal',
            'password': 'cedar-bridge',
        })
        self.assertContains(normal, 'The password is saved')
        self.assertIsNotNone(
            authenticate(username='ben', password='cedar-bridge'),
        )
