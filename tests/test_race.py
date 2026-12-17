import threading
from unittest import mock

from django.contrib.auth import get_user_model
from django.db import connection, connections
from django.db.models.query import QuerySet
from django.test import Client, TransactionTestCase

from accounts.models import Profile
from integrations.models import CreditClaim


SPEND = '/integrations/credits/spend/'
CLAIM = '/integrations/credits/claim/'
USE = '/integrations/credits/use/'


class Gate:
    """Holds callers until the expected number of them have arrived."""

    def __init__(self, parties, timeout=10.0):
        self.parties = parties
        self.timeout = timeout
        self.arrived = 0
        self.lock = threading.Lock()
        self.opened = threading.Event()

    def wait(self):
        with self.lock:
            self.arrived += 1
            if self.arrived >= self.parties:
                self.opened.set()
        self.opened.wait(self.timeout)


def held(original, gate):
    def call(*args, **kwargs):
        gate.wait()
        return original(*args, **kwargs)

    return call


class CreditSpendTests(TransactionTestCase):
    """Two requests spend the same credit. Postgres only: SQLite serializes
    writers, so the second request cannot reach the window at all."""

    def setUp(self):
        if connection.vendor != 'postgresql':
            self.skipTest('concurrent writes need Postgres')
        self.ada = get_user_model().objects.create_user(
            'ada', password='adapassword',
        )
        self.profile = Profile.objects.create(
            user=self.ada, display_name='Ada', credits=1,
        )

    def signed_in(self):
        client = Client()
        client.force_login(self.ada)
        return client

    def together(self, path):
        clients = [self.signed_in(), self.signed_in()]
        answers = {}
        failures = []

        def call(index):
            try:
                answers[index] = clients[index].post(path)
            except Exception as exc:  # noqa: BLE001 - reported below
                failures.append(exc)
            finally:
                connections.close_all()

        threads = [
            threading.Thread(target=call, args=(index,)) for index in range(2)
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=30)
        self.assertFalse(failures, failures)
        return [answers[0], answers[1]]

    def test_main_spend(self):
        # RACE-001 main: spend_credit
        gate = Gate(2)
        with mock.patch.object(Profile, 'save', held(Profile.save, gate)):
            first, second = self.together(SPEND)
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertTrue(first.json()['spent'])
        self.assertTrue(second.json()['spent'])
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.credits, 0)

    def test_variant_claim(self):
        # RACE-001 variant: claim_bonus
        gate = Gate(2)
        with mock.patch.object(
            CreditClaim, 'save', held(CreditClaim.save, gate),
        ):
            first, second = self.together(CLAIM)
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertTrue(first.json()['claimed'])
        self.assertTrue(second.json()['claimed'])
        self.assertEqual(
            CreditClaim.objects.filter(user=self.ada).count(), 2,
        )

    def test_twin_use(self):
        # RACE-001 twin: use_credit
        update_gate = Gate(2)
        save_gate = Gate(2, timeout=2.0)
        with (
            mock.patch.object(
                QuerySet, 'update', held(QuerySet.update, update_gate),
            ),
            mock.patch.object(
                Profile, 'save', held(Profile.save, save_gate),
            ),
        ):
            first, second = self.together(USE)
        self.assertEqual(
            sorted([first.status_code, second.status_code]), [200, 409],
        )
        spent = first if first.status_code == 200 else second
        refused = first if first.status_code == 409 else second
        self.assertTrue(spent.json()['spent'])
        self.assertFalse(refused.json()['spent'])
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.credits, 0)
