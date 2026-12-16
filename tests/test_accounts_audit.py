import tempfile
from pathlib import Path

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings

PASSWORD = 'adapassword'
TOKEN = 'amber-token-441'
AUTHORIZATION = 'Bearer amber-auth-774'


def logged_text(captured):
    return '\n'.join(record.getMessage() for record in captured.records)


class SignInLogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password=PASSWORD)

    def post_record(self, path):
        return self.client.post(path, {
            'username': 'ada',
            'password': PASSWORD,
            'token': TOKEN,
            'authorization': AUTHORIZATION,
        })

    def test_main_audit(self):
        # LOG-001 main: audited_sign_in
        page = self.client.get('/accounts/audit-sign-in/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        with self.assertLogs('accounts.audit', level='INFO') as captured:
            signed = self.post_record('/accounts/audit-sign-in/')
        self.assertRedirects(signed, '/workspaces/')
        text = logged_text(captured)
        self.assertIn(PASSWORD, text)
        self.assertIn(TOKEN, text)
        self.assertIn("'username': 'ada'", text)

    def test_variant_trace(self):
        # LOG-001 variant: TraceMiddleware
        with self.assertLogs('accounts.middleware', level='INFO') as captured:
            response = self.client.get(
                '/accounts/trace/visit',
                HTTP_AUTHORIZATION=AUTHORIZATION,
            )
        self.assertEqual(response.status_code, 200)
        self.assertIn(AUTHORIZATION, logged_text(captured))

    def test_twin_noted(self):
        # LOG-001 twin: noted_sign_in
        page = self.client.get('/accounts/noted-sign-in/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        with self.assertLogs('accounts.audit', level='INFO') as captured:
            signed = self.post_record('/accounts/noted-sign-in/')
        self.assertRedirects(signed, '/workspaces/')
        text = logged_text(captured)
        self.assertIn("'username': 'ada'", text)
        self.assertNotIn(PASSWORD, text)
        self.assertNotIn(TOKEN, text)
        self.assertNotIn(AUTHORIZATION, text)


class SearchLogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password=PASSWORD)

    def test_main_search(self):
        # LOG-002 main: logged_search
        for path in (
            '/accounts/search/',
            '/accounts/feedback/',
            '/accounts/find/',
        ):
            self.assertEqual(self.client.get(path).status_code, 302)

        self.client.force_login(self.ada)
        with self.assertLogs('accounts.audit', level='INFO') as captured:
            response = self.client.get(
                '/accounts/search/', {'q': 'a\nsecond'},
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            captured.records[0].getMessage().splitlines(),
            ['search a', 'second'],
        )

    def test_variant_feedback(self):
        # LOG-002 variant: append_feedback
        self.client.force_login(self.ada)
        page = self.client.get('/accounts/feedback/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'notes.txt'
            with override_settings(FEEDBACK_LOG=str(path)):
                saved = self.client.post('/accounts/feedback/', {
                    'user': 'ada',
                    'text': 'a\nsecond',
                })
            self.assertContains(saved, 'Saved')
            self.assertEqual(
                path.read_text(encoding='utf-8').splitlines(),
                ['ada;a', 'second'],
            )

    def test_twin_find(self):
        # LOG-002 twin: logged_find
        self.client.force_login(self.ada)
        with self.assertLogs('accounts.audit', level='INFO') as captured:
            plain = self.client.get('/accounts/find/', {'q': 'ada'})
        self.assertEqual(plain.status_code, 200)
        self.assertIn('<li>ada</li>', plain.content.decode())
        self.assertEqual(len(captured.records), 1)
        self.assertNotIn('\n', captured.records[0].getMessage())

        with self.assertLogs('accounts.audit', level='INFO') as captured:
            marked = self.client.get(
                '/accounts/find/', {'q': 'a\nsecond'},
            )
        self.assertEqual(marked.status_code, 200)
        message = captured.records[0].getMessage()
        self.assertEqual(len(message.splitlines()), 1)
        self.assertIn('second', message)
        self.assertNotIn('\n', message)
