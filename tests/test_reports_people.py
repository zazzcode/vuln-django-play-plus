from django.contrib.auth import get_user_model
from django.test import TestCase

from accounts.models import Profile


ADA = 'Ada North'
BEN = 'Ben South'
# Fixed password strings, so the order is the same in Python and in the
# database whatever collation it uses.
ADA_PASSWORD = 'pbkdf2_sha256$alpha'
BEN_PASSWORD = 'pbkdf2_sha256$beta'


def listed_names(response):
    body = response.content.decode()
    found = [(body.index(name), name) for name in (ADA, BEN)]
    found.sort()
    return [name for _, name in found]


class PeopleFieldTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user(
            username='ada',
            email='ada@example.invalid',
            password='adapassword',
        )
        cls.ben = user.objects.create_user(
            username='ben',
            email='ben@example.invalid',
            password='benpassword',
        )
        user.objects.filter(pk=cls.ada.pk).update(password=ADA_PASSWORD)
        user.objects.filter(pk=cls.ben.pk).update(password=BEN_PASSWORD)
        cls.ada.password = ADA_PASSWORD
        cls.ben.password = BEN_PASSWORD
        Profile.objects.create(
            user=cls.ada, display_name=ADA, phone='555-0199',
        )
        Profile.objects.create(user=cls.ben, display_name=BEN)

    def setUp(self):
        self.client.force_login(self.ada)
        self.low_first = [ADA, BEN]
        self.high_first = [BEN, ADA]

    def test_main_people_fields(self):
        # ORM-002 main: people_fields
        self.client.logout()
        for path in ('/reports/people/', '/reports/people/sorted/',
                     '/reports/people/columns/'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)

        normal = self.client.get('/reports/people/', {
            'fields': 'display_name',
        })
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, ADA)
        self.assertNotContains(normal, self.ada.password)

        opened = self.client.get('/reports/people/', {
            'fields': 'user__password',
        })
        self.assertContains(opened, self.ada.password)
        self.assertContains(opened, self.ben.password)

    def test_variant_people_sorted(self):
        # ORM-002 variant: PeopleSortedView.get_ordering
        ascending = self.client.get('/reports/people/sorted/', {
            'sort': 'user__password',
        })
        descending = self.client.get('/reports/people/sorted/', {
            'sort': '-user__password',
        })
        self.assertEqual(ascending.status_code, 200)
        self.assertEqual(listed_names(ascending), self.low_first)
        self.assertEqual(listed_names(descending), self.high_first)

    def test_twin_people_columns(self):
        # ORM-002 twin: people_columns
        normal = self.client.get('/reports/people/columns/', {
            'fields': 'display_name',
        })
        self.assertEqual(normal.status_code, 200)
        self.assertContains(normal, ADA)
        self.assertNotContains(normal, self.ada.password)

        opened = self.client.get('/reports/people/columns/', {
            'fields': 'user__password',
        })
        self.assertEqual(opened.status_code, 200)
        self.assertContains(opened, ADA)
        self.assertNotContains(opened, self.ada.password)
        self.assertNotContains(opened, self.ben.password)
        self.assertNotContains(opened, '555-0199')
