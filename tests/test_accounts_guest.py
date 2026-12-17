from django.contrib.auth import get_user_model
from django.test import Client, TestCase


class GuestSessionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')

    def remember(self):
        session = self.client.session
        session['desk'] = 'open'
        session.save()
        return self.client.session.session_key

    def post_name(self, path):
        return self.client.post(path, {
            'username': 'ada',
            'password': 'adapassword',
        })

    def test_main_guest(self):
        # AUTH-010 main: guest_sign_in
        page = self.client.get('/accounts/guest/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        before = self.remember()
        signed = self.post_name('/accounts/guest/')
        self.assertContains(signed, 'Welcome')
        self.assertEqual(self.client.session.session_key, before)
        self.assertEqual(self.client.session['member'], 'ada')
        self.assertEqual(self.client.session['desk'], 'open')

    def test_variant_continue(self):
        # AUTH-010 variant: continue_session
        other = Client()
        session = other.session
        session['member'] = 'ada'
        session.save()
        key = other.session.session_key
        response = self.client.get('/accounts/continue/', {'s': key})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<p id="note">ada</p>', html=True)
        self.assertEqual(self.client.session.session_key, key)
        self.assertEqual(self.client.session['member'], 'ada')

    def test_twin_visitor(self):
        # AUTH-010 twin: visitor_sign_in
        page = self.client.get('/accounts/visitor/')
        self.assertContains(page, 'csrfmiddlewaretoken')
        before = self.remember()
        signed = self.post_name('/accounts/visitor/')
        self.assertContains(signed, 'Welcome')
        self.assertNotEqual(self.client.session.session_key, before)
        self.assertEqual(self.client.session['member'], 'ada')
        self.assertEqual(self.client.session['desk'], 'open')
