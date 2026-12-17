import io
import shutil
import tempfile
import zipfile
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone

from workspaces.models import Membership, Survey, Workspace


MARKER = 'outside-marker'
BYPASS = '....//marker.txt'


def payload(response):
    if getattr(response, 'streaming', False):
        return b''.join(response.streaming_content)
    return response.content


def zip_bytes(name, payload):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w') as archive:
        archive.writestr(name, payload)
    return buffer.getvalue()


class ReportFileTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)
        self.reports = self.folder / 'reports'
        self.reports.mkdir()
        (self.reports / 'notes.txt').write_text('saturday\n')
        (self.folder / 'marker.txt').write_text(MARKER)
        override = override_settings(REPORT_DIR=str(self.reports))
        override.enable()
        self.addCleanup(override.disable)
        self.client.force_login(self.ada)

    def test_main_download(self):
        # FILE-001 main: download_file
        path = '/library/files/'
        self.client.logout()
        self.assertEqual(
            self.client.get(path, {'name': '../marker.txt'}).status_code,
            302,
        )
        self.client.force_login(self.ada)
        notes = self.client.get(path, {'name': 'notes.txt'})
        self.assertEqual(notes.status_code, 200)
        self.assertEqual(payload(notes), b'saturday\n')
        marked = self.client.get(path, {'name': '../marker.txt'})
        self.assertEqual(marked.status_code, 200)
        self.assertEqual(payload(marked), MARKER.encode())

    def test_variant_short(self):
        # FILE-001 variant: download_short
        path = '/library/files/short/'
        plain = self.client.get(path, {'name': 'notes.txt'})
        self.assertEqual(payload(plain), b'saturday\n')
        marked = self.client.get(path, {'name': BYPASS})
        self.assertEqual(marked.status_code, 200)
        self.assertEqual(payload(marked), MARKER.encode())

    def test_twin_inside(self):
        # FILE-001 twin: download_inside
        path = '/library/files/inside/'
        notes = self.client.get(path, {'name': 'notes.txt'})
        self.assertEqual(notes.status_code, 200)
        self.assertEqual(payload(notes), b'saturday\n')
        for name in ('../marker.txt', BYPASS):
            blocked = self.client.get(path, {'name': name})
            self.assertEqual(blocked.status_code, 404, name)


class NamedUploadTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)
        self.media = self.folder / 'media'
        self.media.mkdir()
        override = override_settings(MEDIA_ROOT=str(self.media))
        override.enable()
        self.addCleanup(override.disable)
        self.client.force_login(self.ada)

    def marker_path(self):
        return self.folder / 'marker.txt'

    def upload(self, path, **extra):
        payload = SimpleUploadedFile('notes.txt', b'saturday\n')
        return self.client.post(path, {'file': payload, **extra})

    def test_main_named(self):
        # FILE-002 main: save_named
        path = '/library/uploads/named/'
        self.client.logout()
        self.assertEqual(self.client.post(path).status_code, 302)
        self.client.force_login(self.ada)
        saved = self.upload(path, name='notes.txt')
        self.assertEqual(saved.status_code, 200)
        stored = (self.media / 'notes.txt').read_bytes()
        self.assertEqual(stored, b'saturday\n')
        marked = self.upload(path, name='../marker.txt')
        self.assertEqual(marked.status_code, 200)
        self.assertEqual(self.marker_path().read_text(), 'saturday\n')

    def test_variant_bundle(self):
        # FILE-002 variant: unpack_bundle
        path = '/library/uploads/bundle/'
        plain = SimpleUploadedFile(
            'pack.zip', zip_bytes('notes.txt', b'saturday\n'),
        )
        saved = self.client.post(path, {'file': plain})
        self.assertEqual(saved.status_code, 200)
        stored = (self.media / 'notes.txt').read_bytes()
        self.assertEqual(stored, b'saturday\n')
        marked = SimpleUploadedFile(
            'pack.zip', zip_bytes('../marker.txt', b'saturday\n'),
        )
        opened = self.client.post(path, {'file': marked})
        self.assertEqual(opened.status_code, 200)
        self.assertEqual(self.marker_path().read_bytes(), b'saturday\n')

    def test_twin_pack(self):
        # FILE-002 twin: unpack_pack
        path = '/library/uploads/pack/'
        plain = SimpleUploadedFile(
            'pack.zip', zip_bytes('notes.txt', b'saturday\n'),
        )
        saved = self.client.post(path, {'file': plain})
        self.assertEqual(saved.status_code, 200)
        stored = (self.media / 'notes.txt').read_bytes()
        self.assertEqual(stored, b'saturday\n')
        marked = SimpleUploadedFile(
            'pack.zip', zip_bytes('../marker.txt', b'saturday\n'),
        )
        blocked = self.client.post(path, {'file': marked})
        self.assertEqual(blocked.status_code, 400)
        self.assertFalse(self.marker_path().exists())


class AttachmentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.other = user.objects.create_user('bea', password='beapassword')
        workspace = Workspace.objects.create(name='North', slug='north')
        Membership.objects.create(
            workspace=workspace, user=cls.ada, role=Membership.Role.OWNER,
        )
        cls.survey = Survey.objects.create(
            workspace=workspace,
            author=cls.ada,
            title='Week',
            opens_at=timezone.now(),
        )

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)
        override = override_settings(MEDIA_ROOT=str(self.folder))
        override.enable()
        self.addCleanup(override.disable)
        self.client.force_login(self.ada)

    def html_file(self):
        return SimpleUploadedFile(
            'note.html', b'<p>note</p>', content_type='text/html',
        )

    def test_main_attachment(self):
        # FILE-003 main: show_attachment
        path = '/library/attachments/'
        self.client.logout()
        self.assertEqual(self.client.post(path).status_code, 302)
        self.client.force_login(self.ada)
        text = SimpleUploadedFile('notes.txt', b'saturday\n')
        saved = self.client.post(path, {
            'file': text, 'survey': self.survey.pk,
        })
        self.assertEqual(saved.status_code, 200)
        shown = self.client.get(f'/library/attachments/{saved.json()["id"]}/')
        self.assertEqual(shown.status_code, 200)
        self.assertEqual(payload(shown), b'saturday\n')
        html = self.client.post(path, {
            'file': self.html_file(), 'survey': self.survey.pk,
        })
        page = self.client.get(f'/library/attachments/{html.json()["id"]}/')
        self.assertEqual(page.status_code, 200)
        self.assertTrue(page['Content-Type'].startswith('text/html'))
        self.assertNotIn('attachment', page.get('Content-Disposition', ''))
        self.assertIn(b'<p>note</p>', payload(page))
        self.client.force_login(self.other)
        hidden = self.client.get(
            f'/library/attachments/{html.json()["id"]}/',
        )
        self.assertEqual(hidden.status_code, 404)

    def test_variant_picture(self):
        # FILE-003 variant: PictureForm.clean_file
        path = '/library/pictures/'
        page = self.client.post(path, {'file': self.html_file()})
        self.assertEqual(page.status_code, 200)
        self.assertTrue(page['Content-Type'].startswith('text/html'))
        self.assertNotIn('attachment', page.get('Content-Disposition', ''))
        self.assertIn(b'<p>note</p>', payload(page))

    def test_twin_document(self):
        # FILE-003 twin: send_document
        path = '/library/documents/'
        blocked = self.client.post(path, {
            'file': self.html_file(), 'survey': self.survey.pk,
        })
        self.assertEqual(blocked.status_code, 400)
        self.assertNotIn(b'<p>note</p>', blocked.content)
        text = SimpleUploadedFile('notes.txt', b'saturday\n')
        saved = self.client.post(path, {
            'file': text, 'survey': self.survey.pk,
        })
        self.assertEqual(saved.status_code, 200)
        shown = self.client.get(f'/library/documents/{saved.json()["id"]}/')
        self.assertEqual(shown.status_code, 200)
        self.assertEqual(payload(shown), b'saturday\n')
        self.assertIn('attachment', shown['Content-Disposition'])
        self.assertEqual(shown['X-Content-Type-Options'], 'nosniff')
        self.client.force_login(self.other)
        hidden = self.client.get(
            f'/library/documents/{saved.json()["id"]}/',
        )
        self.assertEqual(hidden.status_code, 404)
