import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings


PAYLOAD = 'x; printf polls-marker > marker.txt #'
MARKER = 'polls-marker'


@unittest.skipIf(sys.platform == 'win32', 'tar and printf')
class ArchivePackTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')

    def setUp(self):
        self.started = os.getcwd()
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder)
        reports = Path(self.folder) / 'reports'
        reports.mkdir()
        (reports / 'notes.txt').write_text('saturday\n')
        override = override_settings(REPORT_DIR=self.folder)
        override.enable()
        self.addCleanup(override.disable)

    def marker_path(self):
        return Path(self.folder) / 'marker.txt'

    def assert_archive(self, name):
        archive = Path(self.folder) / f'{name}.tar'
        self.assertTrue(archive.is_file())
        listed = subprocess.run(
            ['tar', '-tf', str(archive)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertIn('notes.txt', listed.stdout)
        self.assertEqual(os.getcwd(), self.started)

    def test_main_pack(self):
        # CMD-001 main: pack_archive
        path = '/library/archives/'
        posted = {'name': PAYLOAD}
        self.assertEqual(self.client.post(path, posted).status_code, 302)
        self.assertFalse(self.marker_path().exists())
        self.client.force_login(self.ada)
        self.assertEqual(self.client.get(path).status_code, 405)
        self.assertFalse((Path(self.folder) / '.tar').exists())
        made = self.client.post(path, {'name': 'weekly'})
        self.assertEqual(made.status_code, 200)
        self.assertEqual(made['Content-Type'], 'text/plain')
        self.assert_archive('weekly')
        marked = self.client.post(path, posted)
        self.assertEqual(marked.status_code, 200)
        self.assertTrue(self.marker_path().is_file())
        self.assertEqual(self.marker_path().read_text(), MARKER)
        self.assertEqual(
            self.marker_path().resolve().parent, Path(self.folder).resolve(),
        )
        self.assertEqual(os.getcwd(), self.started)

    def test_variant_batch(self):
        # CMD-001 variant: run_line
        path = '/library/archives/batch/'
        posted = {'names': PAYLOAD}
        self.assertEqual(self.client.post(path, posted).status_code, 302)
        self.assertFalse(self.marker_path().exists())
        self.client.force_login(self.ada)
        self.assertEqual(self.client.get(path).status_code, 405)
        made = self.client.post(path, {'names': 'weekly'})
        self.assertEqual(made.status_code, 200)
        self.assertEqual(made['Content-Type'], 'text/plain')
        self.assert_archive('weekly')
        marked = self.client.post(path, posted)
        self.assertEqual(marked.status_code, 200)
        self.assertTrue(self.marker_path().is_file())
        self.assertEqual(self.marker_path().read_text(), MARKER)
        self.assertEqual(
            self.marker_path().resolve().parent, Path(self.folder).resolve(),
        )
        self.assertEqual(os.getcwd(), self.started)

    def test_twin_named(self):
        # CMD-001 twin: pack_named_archive
        path = '/library/archives/named/'
        posted = {'name': PAYLOAD}
        self.assertEqual(self.client.post(path, posted).status_code, 302)
        self.assertFalse(self.marker_path().exists())
        self.client.force_login(self.ada)
        self.assertEqual(self.client.get(path).status_code, 405)
        self.assertFalse((Path(self.folder) / '.tar').exists())
        made = self.client.post(path, {'name': 'weekly'})
        self.assertEqual(made.status_code, 200)
        self.assertEqual(made['Content-Type'], 'text/plain')
        self.assertEqual(made.content.decode(), 'packed')
        self.assert_archive('weekly')
        marked = self.client.post(path, posted)
        self.assertEqual(marked.status_code, 400)
        self.assertFalse(self.marker_path().exists())
        self.assertEqual(os.getcwd(), self.started)
