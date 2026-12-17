import os

from django.test import SimpleTestCase

from integrations.keys import service_key
from integrations.partners import partner_key
from integrations.signing import SIGNING_KEY


class SourceKeyTests(SimpleTestCase):
    def test_main_signing(self):
        # CONF-005 main: SIGNING_KEY
        self.assertEqual(SIGNING_KEY, 'desk-signing-sample')

    def test_variant_partner(self):
        # CONF-005 variant: partner_key
        previous = os.environ.pop('PARTNER_KEY', None)
        self.addCleanup(self._restore, 'PARTNER_KEY', previous)
        self.assertEqual(partner_key(), 'desk-partner-sample')

    def test_twin_service(self):
        # CONF-005 twin: service_key
        previous = os.environ.pop('SERVICE_KEY', None)
        self.addCleanup(self._restore, 'SERVICE_KEY', previous)
        with self.assertRaises(KeyError):
            service_key()
        os.environ['SERVICE_KEY'] = 'desk-service-sample'
        self.assertEqual(service_key(), 'desk-service-sample')

    @staticmethod
    def _restore(name, previous):
        if previous is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = previous
