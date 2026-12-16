import json

from django.contrib.auth import get_user_model
from django.test import TestCase

from accounts.models import Profile


ADA = 'Ada North'
BEN = 'Ben South'


class MemberDirectoryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ada = get_user_model().objects.create_user(
            username='ada',
            email='ada@example.invalid',
            password='adapassword',
        )
        cls.ben = get_user_model().objects.create_user(
            username='ben',
            email='ben@example.invalid',
            password='benpassword',
        )
        Profile.objects.create(user=cls.ada, display_name=ADA)
        Profile.objects.create(user=cls.ben, display_name=BEN)
        cls.prefix = cls.ada.password[:24]
        cls.miss = 'zzz-no-such-prefix'

    def setUp(self):
        self.assertFalse(self.ben.password.startswith(self.prefix))
        self.client.force_login(self.ada)

    def test_main_member_directory(self):
        # ORM-001 main: member_directory
        self.client.logout()
        for path in ('/reports/members/', '/reports/members/find/'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 302)
        self.assertEqual(self.client.post('/api/members/search/').status_code,
                         403)
        self.client.force_login(self.ada)

        normal = self.client.get('/reports/members/', {
            'display_name': ADA,
        })
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, ADA)
        self.assertNotContains(normal, BEN)

        matched = self.client.get('/reports/members/', {
            'user__password__startswith': self.prefix,
        })
        self.assertContains(matched, ADA)
        self.assertNotContains(matched, BEN)

        missed = self.client.get('/reports/members/', {
            'user__password__startswith': self.miss,
        })
        self.assertNotContains(missed, ADA)
        self.assertNotContains(missed, BEN)

    def test_variant_member_search(self):
        # ORM-001 variant: MemberSearchView.get_queryset
        matched = self.client.post(
            '/api/members/search/',
            data=json.dumps({
                'user__password__startswith': self.prefix,
            }),
            content_type='application/json',
        )
        self.assertEqual(matched.status_code, 200)
        names = [item['display_name'] for item in matched.json()]
        self.assertEqual(names, [ADA])

        missed = self.client.post(
            '/api/members/search/',
            data=json.dumps({
                'user__password__startswith': self.miss,
            }),
            content_type='application/json',
        )
        self.assertEqual(missed.json(), [])

    def test_twin_member_find(self):
        # ORM-001 twin: member_find
        normal = self.client.get('/reports/members/find/', {
            'display_name': ADA,
        })
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, ADA)
        self.assertNotContains(normal, BEN)

        for value in (self.prefix, self.miss):
            with self.subTest(value=value):
                response = self.client.get('/reports/members/find/', {
                    'user__password__startswith': value,
                })
                self.assertContains(response, ADA)
                self.assertContains(response, BEN)
