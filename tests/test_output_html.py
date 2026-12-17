from datetime import datetime, timezone
from html.parser import HTMLParser

from django.contrib.auth import get_user_model
from django.test import TestCase

from accounts.models import Profile
from discussion.models import Comment
from workspaces.models import Membership, Survey, Workspace


MARKER = '<img src=x onerror=window.__pollsMarker=1>'
LABEL = '<u>x</u>'
PLAIN = 'Packed lunch'
OPENED = datetime(2020, 1, 1, tzinfo=timezone.utc)


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.text.append(data)


def parse_page(response):
    page = Page()
    page.feed(response.content.decode())
    page.close()
    return page


def tags_named(page, name):
    return [attrs for tag, attrs in page.tags if tag == name]


def page_text(page):
    return ''.join(page.text)


def assert_marker_element(test, response):
    page = parse_page(response)
    images = tags_named(page, 'img')
    test.assertEqual(len(images), 1)
    test.assertEqual(images[0].get('src'), 'x')
    test.assertEqual(images[0].get('onerror'), 'window.__pollsMarker=1')


def assert_marker_text(test, response):
    page = parse_page(response)
    test.assertEqual(tags_named(page, 'img'), [])
    test.assertIn(MARKER, page_text(page))


def assert_label_element(test, response):
    page = parse_page(response)
    test.assertEqual(len(tags_named(page, 'u')), 1)
    test.assertIn('x', page_text(page))


def assert_label_text(test, response):
    page = parse_page(response)
    test.assertEqual(tags_named(page, 'u'), [])
    test.assertIn(LABEL, page_text(page))


def workspace_for(user):
    workspace = Workspace.objects.create(name='North', slug='north')
    Membership.objects.create(
        workspace=workspace, user=user, role=Membership.Role.OWNER,
    )
    return Survey.objects.create(
        workspace=workspace, author=user, title='Routes', opens_at=OPENED,
    )


class CommentBodyTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.survey = workspace_for(cls.ada)

    def setUp(self):
        self.comment = Comment.objects.create(
            survey=self.survey, author=self.ada, body=MARKER,
            created_at=OPENED,
        )

    def test_main_survey_page(self):
        # HTML-001 main: Comment.as_html
        path = f'/discussion/{self.survey.pk}/'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        assert_marker_element(self, response)

    def test_variant_comment_feed(self):
        # HTML-001 variant: comment_list
        path = f'/discussion/{self.survey.pk}/feed/'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        assert_marker_element(self, response)

    def test_twin_comment_thread(self):
        # HTML-001 twin: Comment.as_paragraph
        path = f'/discussion/{self.survey.pk}/thread/'
        self.assertEqual(self.client.get(path).status_code, 302)
        Comment.objects.create(
            survey=self.survey, author=self.ada, body=PLAIN,
            created_at=OPENED,
        )
        self.client.force_login(self.ada)
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        assert_marker_text(self, response)
        self.assertIn(PLAIN, page_text(parse_page(response)))


class ProfileTextTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.profile = Profile.objects.create(
            user=cls.ada, display_name='Ada', bio=PLAIN,
        )

    def test_main_person(self):
        # HTML-002 main: person.html
        path = f'/accounts/people/{self.ada.username}/'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.profile.bio = MARKER
        self.profile.save()
        self.client.force_login(self.ada)
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        assert_marker_element(self, response)

    def test_variant_person_card(self):
        # HTML-002 variant: _card.html
        path = f'/accounts/people/{self.ada.username}/card/'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.profile.bio = MARKER
        self.profile.save()
        self.client.force_login(self.ada)
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        assert_marker_element(self, response)

    def test_twin_person_about(self):
        # HTML-002 twin: about.html
        path = f'/accounts/people/{self.ada.username}/about/'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        plain = self.client.get(path)
        self.assertEqual(plain.status_code, 200)
        self.assertIn(PLAIN, page_text(parse_page(plain)))
        self.assertEqual(tags_named(parse_page(plain), 'img'), [])
        self.profile.bio = MARKER
        self.profile.save()
        marked = self.client.get(path)
        self.assertEqual(marked.status_code, 200)
        assert_marker_text(self, marked)


class CommentSearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        survey = workspace_for(cls.ada)
        Comment.objects.create(
            survey=survey, author=cls.ada, body=PLAIN, created_at=OPENED,
        )

    def test_main_find_comments(self):
        # HTML-003 main: find_comments
        path = '/discussion/find/'
        self.assertEqual(
            self.client.get(path, {'q': MARKER}).status_code, 302,
        )
        self.client.force_login(self.ada)
        response = self.client.get(path, {'q': MARKER})
        self.assertEqual(response.status_code, 200)
        assert_marker_element(self, response)

    def test_variant_suggest(self):
        # HTML-003 variant: suggest
        path = '/discussion/suggest/'
        self.assertEqual(
            self.client.get(path, {'q': MARKER}).status_code, 302,
        )
        self.client.force_login(self.ada)
        response = self.client.get(path, {'q': MARKER})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response['Content-Type'].startswith('text/html'))
        assert_marker_element(self, response)

    def test_twin_lookup_comments(self):
        # HTML-003 twin: lookup_comments
        path = '/discussion/lookup/'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        plain = self.client.get(path, {'q': PLAIN})
        self.assertEqual(plain.status_code, 200)
        self.assertContains(plain, f'<h1>{PLAIN}</h1>', html=True)
        self.assertContains(plain, '<p>1</p>', html=True)
        marked = self.client.get(path, {'q': MARKER})
        self.assertEqual(marked.status_code, 200)
        assert_marker_text(self, marked)


class BadgeLabelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        survey = workspace_for(cls.ada)
        Comment.objects.create(
            survey=survey, author=cls.ada, body=PLAIN, created_at=OPENED,
        )

    def test_main_label_badge(self):
        # HTML-004 main: label_badge
        path = '/discussion/badge/'
        self.assertEqual(
            self.client.get(path, {'label': LABEL}).status_code, 302,
        )
        self.client.force_login(self.ada)
        response = self.client.get(path, {'label': LABEL})
        self.assertEqual(response.status_code, 200)
        assert_label_element(self, response)

    def test_variant_badge_row(self):
        # HTML-004 variant: badge_row
        path = '/discussion/badges/'
        self.assertEqual(
            self.client.get(path, {'label': LABEL}).status_code, 302,
        )
        self.client.force_login(self.ada)
        response = self.client.get(path, {'label': LABEL})
        self.assertEqual(response.status_code, 200)
        assert_label_element(self, response)

    def test_twin_tag_badge(self):
        # HTML-004 twin: tag_badge
        path = '/discussion/tag/'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        plain = self.client.get(path, {'label': 'Notes'})
        self.assertEqual(plain.status_code, 200)
        self.assertContains(plain, '<b>Notes</b>', html=True)
        marked = self.client.get(path, {'label': LABEL})
        self.assertEqual(marked.status_code, 200)
        assert_label_text(self, marked)
