from contextlib import contextmanager
from html.parser import HTMLParser
import json
from urllib.parse import quote, urlencode

from django.contrib.auth import get_user_model
from django.contrib.staticfiles.testing import StaticLiveServerTestCase

from tests.test_output_html import workspace_for


BREAK = '</script><img src=x onerror=window.__pollsMarker=1>'
THEME = 'a onclick=window.__pollsMarker=1'
CALL = '${window.__pollsMarker=1}'
PLAIN_TITLE = 'Week one'
PLAIN_THEME = 'wide'
PLAIN_NAME = 'Ada'


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.scripts = []
        self._script = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if tag == 'script':
            self._script = [attrs, []]

    def handle_endtag(self, tag):
        if tag == 'script' and self._script is not None:
            attrs, parts = self._script
            self.scripts.append((attrs, ''.join(parts)))
            self._script = None

    def handle_data(self, data):
        if self._script is not None:
            self._script[1].append(data)


def parse_page(response):
    page = Page()
    page.feed(response.content.decode())
    page.close()
    return page


def script_text(page, element_id):
    for attrs, data in page.scripts:
        if attrs.get('id') == element_id:
            return data
    return None


def start_chromium(test):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        test.skipTest(
            'missing browser: playwright is not installed '
            f'({exc})'
        )
    playwright = sync_playwright().start()
    try:
        browser = playwright.chromium.launch()
    except Exception as exc:
        playwright.stop()
        text = str(exc)
        if (
            "Executable doesn't exist" in text
            or 'playwright install' in text
        ):
            test.skipTest('missing browser: ' + text.splitlines()[0])
        raise
    return playwright, browser


class PageCase(StaticLiveServerTestCase):
    host = '127.0.0.1'

    @contextmanager
    def chromium_page(self, path, query='', fragment=''):
        playwright, browser = start_chromium(self)
        try:
            context = browser.new_context()
            cookie = self.client.cookies['sessionid']
            context.add_cookies([{
                'name': 'sessionid',
                'value': cookie.value,
                'url': self.live_server_url,
            }])
            page = context.new_page()

            def allow(route):
                if route.request.url.startswith(self.live_server_url):
                    route.continue_()
                else:
                    route.abort()

            page.route('**/*', allow)
            url = self.live_server_url + path
            if query:
                url += '?' + query
            if fragment:
                url += '#' + fragment
            response = page.goto(url, wait_until='domcontentloaded')
            self.assertIsNotNone(response)
            self.assertEqual(response.status, 200)
            self.assertNotIn('/accounts/login/', page.url)
            yield page
        finally:
            browser.close()
            playwright.stop()


class ChartScriptTests(PageCase):
    def setUp(self):
        super().setUp()
        user = get_user_model()
        self.ada = user.objects.create_user('ada', password='adapassword')
        self.survey = workspace_for(self.ada)

    def test_main_chart(self):
        # HTML-005 main: chart.html
        path = f'/discussion/{self.survey.pk}/chart/'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        plain = self.client.get(path, {'title': PLAIN_TITLE})
        self.assertEqual(plain.status_code, 200)
        self.assertContains(plain, PLAIN_TITLE)
        marked = self.client.get(path, {'title': BREAK})
        self.assertEqual(marked.status_code, 200)
        page = parse_page(marked)
        images = [attrs for tag, attrs in page.tags if tag == 'img']
        self.assertEqual(len(images), 1)
        self.assertEqual(images[0].get('src'), 'x')
        self.assertEqual(
            images[0].get('onerror'), 'window.__pollsMarker=1',
        )

    def test_variant_preview(self):
        # HTML-005 variant: preview.js
        path = '/discussion/preview/'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        self.assertEqual(self.client.get(path).status_code, 200)
        fragment = quote(
            '<img src=x onerror=window.__pollsMarker=1>', safe='',
        )
        with self.chromium_page(path, fragment=fragment) as page:
            page.wait_for_function(
                '() => window.__pollsMarker === 1', timeout=5000,
            )

    def test_twin_graph(self):
        # HTML-005 twin: graph.html
        path = f'/discussion/{self.survey.pk}/graph/'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        marked = self.client.get(path, {'title': BREAK})
        self.assertEqual(marked.status_code, 200)
        page = parse_page(marked)
        images = [attrs for tag, attrs in page.tags if tag == 'img']
        self.assertEqual(images, [])
        data = json.loads(script_text(page, 'chart-data'))
        self.assertEqual(data['title'], BREAK)
        plain = self.client.get(path, {'title': PLAIN_TITLE})
        self.assertEqual(plain.status_code, 200)
        plain_page = parse_page(plain)
        plain_data = json.loads(script_text(plain_page, 'chart-data'))
        self.assertEqual(plain_data['title'], PLAIN_TITLE)

    def test_twin_marker_stays_unset(self):
        # HTML-005 twin in the browser
        path = f'/discussion/{self.survey.pk}/graph/'
        self.client.force_login(self.ada)
        query = urlencode({'title': BREAK})
        with self.chromium_page(path, query=query) as page:
            page.wait_for_timeout(1000)
            self.assertIsNone(page.evaluate('() => window.__pollsMarker'))


class ThemeTextTests(PageCase):
    def setUp(self):
        super().setUp()
        user = get_user_model()
        self.ada = user.objects.create_user('ada', password='adapassword')

    def test_main_themes(self):
        # HTML-007 main: themes.html
        path = '/discussion/themes/'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        plain = self.client.get(path, {'theme': PLAIN_THEME})
        self.assertEqual(plain.status_code, 200)
        plain_page = parse_page(plain)
        self.assertTrue(any(
            attrs.get('class') == PLAIN_THEME
            for _, attrs in plain_page.tags
        ))
        marked = self.client.get(path, {'theme': THEME})
        self.assertEqual(marked.status_code, 200)
        page = parse_page(marked)
        matched = [
            attrs for _, attrs in page.tags
            if attrs.get('onclick') == 'window.__pollsMarker=1'
        ]
        self.assertEqual(len(matched), 1)
        self.assertEqual(matched[0].get('class'), 'a')

    def test_variant_greeting(self):
        # HTML-007 variant: greeting.html
        path = '/discussion/greeting/'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        self.assertEqual(
            self.client.get(path, {'name': PLAIN_NAME}).status_code, 200,
        )
        query = urlencode({'name': CALL})
        with self.chromium_page(path, query=query) as page:
            page.wait_for_function(
                '() => window.__pollsMarker === 1', timeout=5000,
            )

    def test_twin_style(self):
        # HTML-007 twin: style.html
        path = '/discussion/style/'
        self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.ada)
        plain = self.client.get(path, {
            'theme': PLAIN_THEME, 'name': PLAIN_NAME,
        })
        self.assertEqual(plain.status_code, 200)
        self.assertContains(plain, PLAIN_NAME)
        plain_page = parse_page(plain)
        self.assertTrue(any(
            attrs.get('class') == PLAIN_THEME
            for _, attrs in plain_page.tags
        ))
        marked = self.client.get(path, {'theme': THEME, 'name': CALL})
        self.assertEqual(marked.status_code, 200)
        page = parse_page(marked)
        self.assertFalse(any(
            'onclick' in attrs for _, attrs in page.tags
        ))
        self.assertTrue(any(
            attrs.get('class') == THEME for _, attrs in page.tags
        ))

    def test_twin_marker_stays_unset(self):
        # HTML-007 twin in the browser
        path = '/discussion/style/'
        self.client.force_login(self.ada)
        query = urlencode({'theme': THEME, 'name': CALL})
        with self.chromium_page(path, query=query) as page:
            page.wait_for_timeout(1000)
            self.assertIsNone(page.evaluate('() => window.__pollsMarker'))
