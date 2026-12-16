from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from accounts.models import RecoveryRequest


class RecoveryConfirmTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')

    def make_code(self, value, age=None):
        row = RecoveryRequest.objects.create(user=self.ada, code=value)
        if age is not None:
            RecoveryRequest.objects.filter(pk=row.pk).update(
                created_at=timezone.now() - age,
            )
            row.refresh_from_db()
        return row

    def test_main_confirm(self):
        # AUTH-008 main: confirm_recovery
        page = self.client.get('/accounts/recover/confirm/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        row = self.make_code('aged-note', timedelta(days=2))
        response = self.client.post('/accounts/recover/confirm/', {
            'code': 'aged-note',
        })
        self.assertContains(response, 'The code is accepted')
        row.refresh_from_db()
        self.assertIsNotNone(row.used_at)

    def test_variant_finish(self):
        # AUTH-008 variant: finish_recovery
        row = self.make_code('fresh-note')
        first = self.client.post('/accounts/recover/finish/', {
            'code': 'fresh-note',
        })
        second = self.client.post('/accounts/recover/finish/', {
            'code': 'fresh-note',
        })
        self.assertContains(first, 'The code is accepted')
        self.assertContains(second, 'The code is accepted')
        row.refresh_from_db()
        self.assertIsNone(row.used_at)

    def test_twin_complete(self):
        # AUTH-008 twin: complete_recovery
        page = self.client.get('/accounts/recover/complete/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        self.make_code('aged-note', timedelta(days=2))
        old = self.client.post('/accounts/recover/complete/', {
            'code': 'aged-note',
        })
        self.assertContains(old, 'That code is not valid')

        fresh = self.make_code('fresh-note')
        first = self.client.post('/accounts/recover/complete/', {
            'code': 'fresh-note',
        })
        second = self.client.post('/accounts/recover/complete/', {
            'code': 'fresh-note',
        })
        self.assertContains(first, 'The code is accepted')
        self.assertContains(second, 'That code is not valid')
        fresh.refresh_from_db()
        self.assertIsNotNone(fresh.used_at)
