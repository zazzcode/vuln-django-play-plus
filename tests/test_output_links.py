from html.parser import HTMLParser

from django.contrib.auth import get_user_model
from django.test import TestCase

from accounts.models import Profile
from tests.test_output_html import (
    PLAIN, assert_marker_element, page_text, parse_page, tags_named,
)


NOTE = '<img src="x" onerror="window.__pollsMarker=1">'
SCRIPT_ADDRESS = 'javascript:window.__pollsMarker=1'
SITE = 'https://example.test'


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


def hrefs(response):
    page = Page()
    page.feed(response.content.decode())
    page.close()
    return [attrs.get('href', '') for tag, attrs in page.tags if tag == 'a']


class WebsiteLinkTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.profile = Profile.objects.create(
            user=cls.ada, display_name='Ada', bio=PLAIN, website=SITE,
        )

    def test_main_links(self):
        # HTML-006 main: links.html
        path = f'/accounts/people/{self.ada.username}/links/'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.profile.website = SCRIPT_ADDRESS
        self.profile.save()
        self.client.force_login(self.ada)
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        self.assertIn(SCRIPT_ADDRESS, hrefs(response))

    def test_variant_notes(self):
        # HTML-006 variant: render_notes
        path = f'/accounts/people/{self.ada.username}/notes/'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        plain = self.client.get(path)
        self.assertEqual(plain.status_code, 200)
        self.assertIn(PLAIN, page_text(parse_page(plain)))
        self.assertEqual(tags_named(parse_page(plain), 'img'), [])
        self.profile.bio = NOTE
        self.profile.save()
        marked = self.client.get(path)
        self.assertEqual(marked.status_code, 200)
        assert_marker_element(self, marked)

    def test_twin_contact(self):
        # HTML-006 twin: web_link
        path = f'/accounts/people/{self.ada.username}/contact/'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        plain = self.client.get(path)
        self.assertEqual(plain.status_code, 200)
        self.assertIn(SITE, hrefs(plain))
        self.profile.website = SCRIPT_ADDRESS
        self.profile.save()
        marked = self.client.get(path)
        self.assertEqual(marked.status_code, 200)
        found = hrefs(marked)
        self.assertNotIn(SCRIPT_ADDRESS, found)
        self.assertFalse(any(
            item.lower().startswith('javascript:') for item in found
        ))
