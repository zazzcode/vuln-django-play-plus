import os
from pathlib import Path
import subprocess
import sys

from django.test import SimpleTestCase


ROOT = Path(__file__).resolve().parents[1]

HOSTS = r"""
import sys

name = sys.argv[1]
module = __import__(name, fromlist=['DEBUG'])
print(module.DEBUG)
print(','.join(getattr(module, 'ALLOWED_HOSTS', [])))
print(getattr(module, 'SESSION_COOKIE_SECURE', False))
print(getattr(module, 'CSRF_COOKIE_SECURE', False))
"""


def read_module(name):
    env = {
        'PATH': os.environ.get('PATH', ''),
        'PYTHONPATH': str(ROOT),
        'PYTHONDONTWRITEBYTECODE': '1',
    }
    completed = subprocess.run(
        [sys.executable, '-c', HOSTS, name],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=20,
        check=True,
    )
    debug, hosts, session_secure, csrf_secure = (
        completed.stdout.strip().splitlines()
    )
    return {
        'debug': debug == 'True',
        'hosts': hosts.split(',') if hosts else [],
        'session_secure': session_secure == 'True',
        'csrf_secure': csrf_secure == 'True',
    }


class HostSettingsTests(SimpleTestCase):
    def test_main_hosted(self):
        # CONF-002 main: settings_hosted.DEBUG
        values = read_module('vuln_django.settings_hosted')
        self.assertTrue(values['debug'])
        self.assertEqual(values['hosts'], ['*'])

    def test_variant_partner(self):
        # CONF-002 variant: settings_partner.DEBUG
        values = read_module('vuln_django.settings_partner')
        self.assertTrue(values['debug'])

    def test_twin_regional(self):
        # CONF-002 twin: settings_regional.DEBUG
        values = read_module('vuln_django.settings_regional')
        self.assertFalse(values['debug'])
        self.assertEqual(values['hosts'], ['regional.test'])
        self.assertTrue(values['session_secure'])
        self.assertTrue(values['csrf_secure'])
