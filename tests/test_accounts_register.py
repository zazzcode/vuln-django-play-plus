import json

from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.hashers import get_hasher
from django.test import TestCase


PASSWORD = 'cedar-window'


class AccountCreateTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model()
        cls.ada = cls.user.objects.create_user(
            'ada', password='adapassword',
        )

    def test_main_register(self):
        # AUTH-002 main: register
        self.assertEqual(self.client.post('/api/users/').status_code, 403)
        page = self.client.get('/accounts/register/')
        self.assertContains(page, 'csrfmiddlewaretoken')

        taken = self.client.post('/accounts/register/', {
            'username': 'ada',
            'password': PASSWORD,
        })
        self.assertEqual(taken.status_code, 200)
        self.ada.refresh_from_db()
        self.assertNotEqual(self.ada.password, PASSWORD)

        response = self.client.post('/accounts/register/', {
            'username': 'mina',
            'password': PASSWORD,
        })
        self.assertRedirects(response, '/accounts/login/')
        created = self.user.objects.get(username='mina')
        self.assertEqual(created.password, PASSWORD)

    def test_variant_api_user(self):
        # AUTH-002 variant: UserCreateSerializer
        self.client.force_login(self.ada)
        response = self.client.post(
            '/api/users/',
            data=json.dumps({
                'username': 'nils',
                'password': PASSWORD,
            }),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 201)
        created = self.user.objects.get(username='nils')
        self.assertEqual(created.password, PASSWORD)
        self.assertEqual(response.json()['username'], 'nils')
        self.assertNotIn('password', response.json())

    def test_twin_join(self):
        # AUTH-002 twin: join
        page = self.client.get('/accounts/join/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        response = self.client.post('/accounts/join/', {
            'username': 'otto',
            'password': PASSWORD,
        })
        self.assertRedirects(response, '/accounts/login/')
        created = self.user.objects.get(username='otto')
        self.assertTrue(
            created.password.startswith(get_hasher().algorithm),
        )
        self.assertNotEqual(created.password, PASSWORD)
        self.assertIsNotNone(
            authenticate(username='otto', password=PASSWORD),
        )
