import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings


NOTE = 'saturday'
HELP = '--help'


@unittest.skipIf(sys.platform == 'win32', 'grep')
class FileSearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')

    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder)
        (Path(self.folder) / 'notes.txt').write_text(NOTE + '\n')
        override = override_settings(REPORT_DIR=self.folder)
        override.enable()
        self.addCleanup(override.disable)

    def test_main_search(self):
        # CMD-002 main: search_files
        path = '/library/search/'
        self.assertEqual(
            self.client.get(path, {'term': HELP}).status_code, 302,
        )
        self.client.force_login(self.ada)
        found = self.client.get(path, {'term': NOTE})
        self.assertEqual(found.status_code, 200)
        self.assertEqual(found['Content-Type'], 'text/plain')
        body = found.content.decode()
        self.assertIn(NOTE, body)
        self.assertIn('notes.txt', body)
        helped = self.client.get(path, {'term': HELP})
        self.assertEqual(helped.status_code, 200)
        self.assertIn('usage: grep', helped.content.decode().lower())

    def test_variant_options(self):
        # CMD-002 variant: search_with_options
        path = '/library/search/options/'
        self.assertEqual(
            self.client.get(path, {'options': HELP}).status_code, 302,
        )
        self.client.force_login(self.ada)
        found = self.client.get(path, {'options': f'-r -e {NOTE}'})
        self.assertEqual(found.status_code, 200)
        self.assertEqual(found['Content-Type'], 'text/plain')
        body = found.content.decode()
        self.assertIn(NOTE, body)
        self.assertIn('notes.txt', body)
        helped = self.client.get(path, {'options': HELP})
        self.assertEqual(helped.status_code, 200)
        self.assertIn('usage: grep', helped.content.decode().lower())

    def test_twin_plain(self):
        # CMD-002 twin: search_plain
        path = '/library/search/plain/'
        self.assertEqual(
            self.client.get(path, {'term': HELP}).status_code, 302,
        )
        self.client.force_login(self.ada)
        found = self.client.get(path, {'term': NOTE})
        self.assertEqual(found.status_code, 200)
        self.assertEqual(found['Content-Type'], 'text/plain')
        body = found.content.decode()
        self.assertIn(NOTE, body)
        self.assertIn('notes.txt', body)
        self.assertNotIn('usage: grep', body.lower())
        helped = self.client.get(path, {'term': HELP})
        self.assertEqual(helped.status_code, 200)
        helped_body = helped.content.decode()
        self.assertNotIn('usage: grep', helped_body.lower())
        self.assertNotIn(NOTE, helped_body)
