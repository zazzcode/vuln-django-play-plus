import hashlib
import random
from datetime import date
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password
from django.core import mail
from django.test import TestCase

from accounts.models import RecoveryRequest


class RecoveryCodeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user(
            'ada', email='ada@example.invalid', password='adapassword',
        )

    def issued(self, path):
        mail.outbox.clear()
        response = self.client.post(path, {
            'email': 'ada@example.invalid',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        return mail.outbox[0].body

    def test_main_code(self):
        # AUTH-006 main: new_code
        page = self.client.get('/accounts/recover/code/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        state = random.getstate()
        try:
            random.seed(2401)
            expected = f'{random.randint(0, 999999):06d}'
            random.seed(2401)
            first = self.issued('/accounts/recover/code/')
            random.seed(2401)
            second = self.issued('/accounts/recover/code/')
        finally:
            random.setstate(state)
        self.assertEqual(first, expected)
        self.assertEqual(second, expected)
        stored = RecoveryRequest.objects.filter(user=self.ada)
        self.assertEqual(
            list(stored.values_list('code', flat=True)),
            [expected, expected],
        )

    def test_variant_link(self):
        # AUTH-006 variant: link_code
        when = date(2026, 6, 15)
        expected = hashlib.sha1(
            ('ada@example.invalid' + when.isoformat()).encode(),
        ).hexdigest()
        with patch('accounts.codes.date') as frozen:
            frozen.today.return_value = when
            first = self.issued('/accounts/recover/link/')
            second = self.issued('/accounts/recover/link/')
        self.assertEqual(first, expected)
        self.assertEqual(second, expected)

    def test_twin_letter(self):
        # AUTH-006 twin: fresh_code
        page = self.client.get('/accounts/recover/letter/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        first = self.issued('/accounts/recover/letter/')
        second = self.issued('/accounts/recover/letter/')
        self.assertNotEqual(first, second)
        rows = list(
            RecoveryRequest.objects.filter(user=self.ada).order_by('pk'),
        )
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0].code, '')
        self.assertEqual(rows[1].code, '')
        self.assertTrue(check_password(first, rows[0].code_digest))
        self.assertTrue(check_password(second, rows[1].code_digest))
        self.assertNotEqual(rows[0].code_digest, first)
        self.assertNotEqual(rows[1].code_digest, second)
