import os
import re
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client, TestCase
from django.utils.html import escape

from accounts.models import Profile
from discussion.models import Comment
from workspaces.models import Membership, Survey


class WorkspacePagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(os.environ, DJANGO_SUPERUSER_USERNAME='admin'):
            call_command('load_demo', force=True)
        cls.users = get_user_model().objects.in_bulk(field_name='username')
        cls.north = Survey.objects.get(title='Community garden')
        cls.north_draft = Survey.objects.get(title='Trail improvements')
        cls.south_draft = Survey.objects.get(title='Street trees')

    def survey_paths(self, survey, slug=None):
        slug = slug or survey.workspace.slug
        detail = f'/workspaces/{slug}/surveys/{survey.pk}/'
        return detail, f'{detail}results/'

    def all_survey_paths(self, survey):
        return (*self.survey_paths(survey),
                f'/discussion/{survey.pk}/comments/')

    def test_anonymous_requests_redirect_to_login(self):
        for path in ('/workspaces/', '/workspaces/north/',
                     *self.all_survey_paths(self.north)):
            with self.subTest(path=path):
                self.assertRedirects(
                    self.client.get(path), f'/accounts/login/?next={path}',
                )

    def test_workspace_list_and_draft_visibility_use_each_membership(self):
        for user, visible, absent in (
            ('ada', ('North',), ('South',)),
            ('ben', ('North', 'South'), ()),
            ('cleo', ('North',), ('South',)),
            ('dan', ('South',), ('North',)),
            ('admin', (), ('North', 'South')),
        ):
            with self.subTest(user=user):
                self.client.force_login(self.users[user])
                response = self.client.get('/workspaces/')
                for title in visible:
                    self.assertContains(response, title)
                for title in absent:
                    self.assertNotContains(response, title)
        for user, path, published, draft, can_see in (
            ('ada', 'north', 'Community garden', self.north_draft, True),
            ('cleo', 'north', 'Community garden', self.north_draft, True),
            ('ben', 'north', 'Community garden', self.north_draft, False),
            ('ben', 'south', 'Weekend market', self.south_draft, True),
            ('dan', 'south', 'Weekend market', self.south_draft, False),
        ):
            with self.subTest(user=user, path=path):
                self.client.force_login(self.users[user])
                response = self.client.get(f'/workspaces/{path}/')
                self.assertContains(response, published)
                if can_see:
                    self.assertContains(response, draft.title)
                else:
                    self.assertNotContains(response, draft.title)
                for url in self.all_survey_paths(draft):
                    self.assertEqual(self.client.get(url).status_code,
                                     200 if can_see else 404)

    def test_non_members_and_mismatched_workspace_receive_404(self):
        for user, paths in (
            ('dan', ('/workspaces/north/',
                     *self.all_survey_paths(self.north))),
            ('ben', self.survey_paths(self.north, slug='south')),
            ('admin', ('/workspaces/north/',
                       *self.all_survey_paths(self.north))),
        ):
            self.client.force_login(self.users[user])
            for path in paths:
                with self.subTest(user=user, path=path):
                    self.assertEqual(self.client.get(path).status_code, 404)

    def test_rendered_results_and_comments_omit_private_data(self):
        self.north.option_set.filter(position=1).update(
            text='Garden beds', votes=417,
        )
        self.south_draft.option_set.filter(position=1).update(
            text='Maple trees', votes=832,
        )
        Survey.objects.filter(pk=self.north.pk).update(
            passcode='private-passcode',
        )
        Membership.objects.filter(user=self.users['ben']).update(
            note='private-membership-note',
        )
        Profile.objects.filter(user=self.users['ada']).update(
            phone='private-phone', bio='private-bio', website='private-site',
        )
        marker = '<em>plain comment</em>'
        Comment.objects.filter(survey=self.north, is_hidden=False).update(
            body=marker,
        )
        self.client.force_login(self.users['ben'])
        detail_url, results_url, comments_url = self.all_survey_paths(
            self.north,
        )
        detail = self.client.get(detail_url)
        self.assertContains(detail, self.north.title)
        response = self.client.get(results_url)
        for option in self.north.option_set.all():
            self.assertContains(
                response, f'<tr><th scope="row">{option.text}</th>'
                f'<td>{option.votes}</td></tr>', html=True,
            )
        self.assertNotContains(response, 'Maple trees')
        self.assertNotContains(response, '>832<')
        comments = self.client.get(comments_url)
        self.assertContains(comments, escape(marker))
        self.assertNotContains(comments, marker)
        for hidden in self.north.comment_set.filter(is_hidden=True):
            self.assertNotContains(comments, hidden.body)
        for response in (self.client.get('/workspaces/'),
                         self.client.get('/workspaces/north/'),
                         detail, response, comments):
            for value in ('private-passcode', 'private-membership-note',
                          'private-phone', 'private-bio', 'private-site'):
                self.assertNotContains(response, value)

    def test_sign_in_and_sign_out_use_csrf_and_preserve_next(self):
        client = Client(enforce_csrf_checks=True)
        login = '/accounts/login/'
        logout = '/accounts/logout/'
        credentials = {'username': 'ben', 'password': 'benpassword'}
        index = '/workspaces/'
        next_url = '/workspaces/south/'
        self.assertEqual(client.post(login, credentials).status_code, 403)
        for target in ('', next_url, 'https://example.invalid/'):
            page = client.get(login, {'next': target})
            self.assertEqual(page.status_code, 200)
            if target == next_url:
                field = re.search(
                    r'<input type="hidden" name="next" value="([^"]*)"',
                    page.content.decode(),
                )
                self.assertIsNotNone(field)
                self.assertEqual(field[1], next_url)
                target = field[1]
            token = client.cookies['csrftoken'].value
            self.assertRedirects(
                client.post(login, {**credentials, 'next': target,
                                    'csrfmiddlewaretoken': token}),
                next_url if target == next_url else index,
            )
            self.assertEqual(client.get(logout).status_code, 405)
            self.assertEqual(client.post(logout).status_code, 403)
            self.assertEqual(client.get(index).status_code, 200)
            token = client.cookies['csrftoken'].value
            self.assertRedirects(client.post(
                logout, {'csrfmiddlewaretoken': token},
            ), login)
            self.assertRedirects(client.get(index), f'{login}?next={index}')

    def test_logout_always_returns_to_login(self):
        logout = '/accounts/logout/'
        login = '/accounts/login/'
        for url, data in ((logout + '?next=/polls/', {}),
                          (logout, {'next': '/polls/'})):
            with self.subTest(url=url):
                self.client.force_login(self.users['ben'])
                self.assertRedirects(self.client.post(url, data), login)
                self.assertRedirects(self.client.get('/workspaces/'),
                                     f'{login}?next=/workspaces/')

    def test_api_root_uses_session_authentication(self):
        response = self.client.get('/api/')
        self.assertEqual(response.status_code, 403)
        self.assertTrue(self.client.login(username='ben',
                                          password='benpassword'))
        response = self.client.get('/api/', HTTP_ACCEPT='text/html,*/*;q=0.8')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {})

    def test_request_logging_keeps_workspace_credentials_private(self):
        client = Client(enforce_csrf_checks=True)
        password = 'synthetic-password-marker'
        cookie = 'synthetic-cookie-marker'
        client.cookies['demo'] = cookie
        with self.assertLogs('django.request', level='DEBUG') as captured:
            response = client.post('/accounts/login/', {
                'username': 'ben', 'password': password,
            })
            self.assertEqual(response.status_code, 403)
            client.force_login(self.users['ben'])
            for path in ('/workspaces/missing/', '/discussion/0/comments/',
                         '/api/missing/'):
                self.assertEqual(client.get(path).status_code, 404)
        logs = '\n'.join(captured.output)
        self.assertNotIn(password, logs)
        self.assertNotIn(cookie, logs)

        with self.assertLogs('django.request', level='DEBUG') as captured:
            self.assertEqual(client.get('/polls/missing/path/').status_code,
                             404)
        self.assertIn(cookie, '\n'.join(captured.output))
