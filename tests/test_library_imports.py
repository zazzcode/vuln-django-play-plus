import base64
import json
import pickle
import shutil
import tempfile
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from workspaces.models import Membership, Option, Survey, Workspace


TUPLE_TEXT = '!!python/tuple [1, 2]\n'
SURVEY_TEXT = 'title: Week\nchoices:\n  - morning\n'
NORMAL_XML = (
    '<survey><title>Week</title><choice>morning</choice></survey>'
)


def plant_marker(path):
    Path(path).write_text('marked')
    return {'name': 'weekday', 'state': {'shown': 'open'}}


def marker_data(path):
    class Planter:
        def __reduce__(self):
            return (plant_marker, (str(path),))

    raw = pickle.dumps(Planter())
    return base64.b64encode(raw).decode('ascii')


def view_data():
    payload = {'name': 'weekday', 'state': {'shown': 'open'}}
    return base64.b64encode(pickle.dumps(payload)).decode('ascii')


class ImportCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        workspace = Workspace.objects.create(name='North', slug='north')
        Membership.objects.create(
            workspace=workspace, user=cls.ada, role=Membership.Role.OWNER,
        )
        cls.workspace = workspace

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)
        self.marker = self.folder / 'marker.txt'
        self.client.force_login(self.ada)

    def entity_xml(self, marker):
        marker.write_text('ink-mark')
        uri = marker.resolve().as_uri()
        return (
            '<?xml version="1.0"?>'
            '<!DOCTYPE survey ['
            f'<!ENTITY marker SYSTEM "{uri}">'
            ']>'
            '<survey><title>&marker;</title></survey>'
        )

    def stored_title(self, title):
        return Survey.objects.filter(
            workspace=self.workspace, title=title,
        ).exists()


class SavedViewImportTests(ImportCase):
    def test_main_import(self):
        # DATA-001 main: import_view
        path = '/library/views/import/'
        self.client.logout()
        self.assertEqual(self.client.post(path).status_code, 302)
        self.client.force_login(self.ada)
        saved = self.client.post(path, {'data': view_data()})
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.json()['name'], 'weekday')
        marked = self.marker
        opened = self.client.post(path, {'data': marker_data(marked)})
        self.assertEqual(opened.status_code, 200)
        self.assertEqual(marked.read_text(), 'marked')

    def test_variant_field(self):
        # DATA-001 variant: StateField.from_db_value
        from library.models import StoredView

        path = '/api/views/'
        self.client.logout()
        self.assertEqual(self.client.patch(path + '1/').status_code, 403)
        self.client.force_login(self.ada)
        item = StoredView.objects.create(
            owner=self.ada, name='weekday', state={'shown': 'open'},
        )
        plain = self.client.patch(
            f'{path}{item.pk}/',
            data=json.dumps({'name': 'weekend'}),
            content_type='application/json',
        )
        self.assertEqual(plain.status_code, 200)
        self.assertEqual(plain.json()['name'], 'weekend')
        marked = self.marker
        opened = self.client.patch(
            f'{path}{item.pk}/',
            data=json.dumps({'state': marker_data(marked)}),
            content_type='application/json',
        )
        self.assertEqual(opened.status_code, 200)
        self.assertEqual(marked.read_text(), 'marked')

    def test_twin_load(self):
        # DATA-001 twin: load_view
        path = '/library/views/load/'
        marked = self.marker
        blocked = self.client.post(path, {'data': marker_data(marked)})
        self.assertEqual(blocked.status_code, 400)
        self.assertFalse(marked.exists())
        saved = self.client.post(path, {'data': json.dumps({
            'name': 'weekday', 'state': {'shown': 'open'},
        })})
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.json()['name'], 'weekday')
        rejected = self.client.post(path, {'data': json.dumps({
            'name': 'weekday', 'state': {'shown': 1},
        })})
        self.assertEqual(rejected.status_code, 400)


class SurveyYamlTests(ImportCase):
    def test_main_yaml(self):
        # DATA-002 main: import_survey
        path = '/library/surveys/import/'
        self.client.logout()
        self.assertEqual(self.client.post(path).status_code, 302)
        self.client.force_login(self.ada)
        saved = self.client.post(path, {'body': SURVEY_TEXT})
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.json()['title'], 'Week')
        self.assertTrue(self.stored_title('Week'))
        self.assertTrue(Option.objects.filter(text='morning').exists())
        opened = self.client.post(path, {'body': TUPLE_TEXT})
        self.assertEqual(opened.status_code, 200)
        self.assertEqual(opened.json()['kind'], 'tuple')
        self.assertEqual(opened.json()['items'], [1, 2])

    def test_import_uses_earliest_membership(self):
        later = Workspace.objects.create(name='Later', slug='later')
        Membership.objects.create(
            workspace=later, user=self.ada, role=Membership.Role.OWNER,
        )
        saved = self.client.post(
            '/library/surveys/import/', {'body': SURVEY_TEXT},
        )
        self.assertEqual(saved.status_code, 200)
        survey = Survey.objects.get(pk=saved.json()['id'])
        self.assertEqual(survey.workspace_id, self.workspace.pk)

    def test_variant_readers(self):
        # DATA-002 variant: READERS
        path = '/library/surveys/import/many/'
        survey = SimpleUploadedFile('week.yml', SURVEY_TEXT.encode())
        saved = self.client.post(path, {'file': survey})
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.json()['title'], 'Week')
        note = SimpleUploadedFile('note.yml', TUPLE_TEXT.encode())
        opened = self.client.post(path, {'file': note})
        self.assertEqual(opened.status_code, 200)
        self.assertEqual(opened.json()['kind'], 'tuple')
        self.assertEqual(opened.json()['items'], [1, 2])

    def test_twin_read(self):
        # DATA-002 twin: read_survey
        path = '/library/surveys/read/'
        blocked = self.client.post(path, {'body': TUPLE_TEXT})
        self.assertEqual(blocked.status_code, 400)
        self.assertNotIn('tuple', blocked.content.decode())
        saved = self.client.post(path, {'body': SURVEY_TEXT})
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.json()['title'], 'Week')
        self.assertTrue(self.stored_title('Week'))


class SurveyXmlTests(ImportCase):
    def post_xml(self, path, body):
        return self.client.post(
            path, data=body, content_type='application/xml',
        )

    def test_main_xml(self):
        # DATA-003 main: import_xml
        path = '/library/surveys/xml/'
        self.client.logout()
        self.assertEqual(self.client.post(path).status_code, 302)
        self.client.force_login(self.ada)
        saved = self.post_xml(path, NORMAL_XML)
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.json()['title'], 'Week')
        self.assertTrue(self.stored_title('Week'))
        document = self.entity_xml(self.folder / 'marker.txt')
        opened = self.post_xml(path, document)
        self.assertEqual(opened.status_code, 200)
        self.assertEqual(opened.json()['title'], 'ink-mark')

    def test_variant_stream(self):
        # DATA-003 variant: stream_xml
        path = '/library/surveys/xml/stream/'
        saved = self.post_xml(path, NORMAL_XML)
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.json()['title'], 'Week')
        document = self.entity_xml(self.folder / 'marker.txt')
        opened = self.post_xml(path, document)
        self.assertEqual(opened.status_code, 200)
        self.assertEqual(opened.json()['title'], 'ink-mark')

    def test_twin_read(self):
        # DATA-003 twin: read_xml
        path = '/library/surveys/xml/read/'
        blocked = self.post_xml(
            path, self.entity_xml(self.folder / 'marker.txt'),
        )
        self.assertEqual(blocked.status_code, 200)
        self.assertEqual(blocked.json()['title'], '')
        self.assertNotIn('ink-mark', blocked.content.decode())
        saved = self.post_xml(path, NORMAL_XML)
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.json()['title'], 'Week')
        self.assertTrue(self.stored_title('Week'))
