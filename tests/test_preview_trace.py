from django.contrib.auth import get_user_model
from django.test import TestCase

from api.models import ShelfItem


TOKEN = 'Bearer shelf-note-441'

PREVIEW_PATHS = (
    '/api/preview/catalog/',
    '/api/preview/cart/',
    '/api/preview/order/',
    '/api/preview/hours/',
)

LISTED_CATALOG = '/api/preview/listed/catalog/'


def logged_text(captured):
    return '\n'.join(record.getMessage() for record in captured.records)


def first_prefix(messages, prefix):
    for index, message in enumerate(messages):
        if message.startswith(prefix):
            return index
    raise AssertionError(prefix)


class PreviewTraceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        ShelfItem.objects.create(sku='notebook', cents=1250)
        ShelfItem.objects.create(sku='pencil', cents=250)

    def setUp(self):
        self.client.force_login(self.ada)

    def test_token_logged(self):
        # CALL-002 main: PreviewTrace. Variant: apply_store_context.
        for path in PREVIEW_PATHS:
            for method in ('get', 'post'):
                with self.assertLogs('api.preview', level='INFO') as captured:
                    response = getattr(self.client, method)(
                        path, HTTP_AUTHORIZATION=TOKEN,
                    )
                self.assertEqual(response.status_code, 200, path)
                self.assertIn(TOKEN, logged_text(captured))

    def test_listed_omits_token(self):
        # CALL-002 twin: listed prefix
        for method in ('get', 'post'):
            with self.assertLogs('api.preview', level='INFO') as captured:
                response = getattr(self.client, method)(
                    LISTED_CATALOG,
                    {'sku': 'notebook'},
                    HTTP_AUTHORIZATION=TOKEN,
                )
            self.assertEqual(response.status_code, 200)
            text = logged_text(captured)
            self.assertNotIn(TOKEN, text)
            self.assertIn(method.upper(), text)
            self.assertIn(LISTED_CATALOG, text)
            self.assert_event_order(captured.records)

    def test_event_order(self):
        for path in (PREVIEW_PATHS[0], PREVIEW_PATHS[3]):
            with self.assertLogs('api.preview', level='INFO') as captured:
                response = self.client.get(
                    path,
                    {'sku': 'notebook'},
                    HTTP_AUTHORIZATION=TOKEN,
                )
            self.assertEqual(response.status_code, 200, path)
            messages = [record.getMessage() for record in captured.records]
            self.assert_event_order(captured.records)
            token_at = [
                index for index, message in enumerate(messages)
                if TOKEN in message
            ]
            self.assertEqual(len(token_at), 2, path)
            self.assertLess(
                first_prefix(messages, 'trace.enter'), token_at[0],
            )
            self.assertLess(token_at[0], first_prefix(messages, 'store.enter'))
            self.assertLess(
                first_prefix(messages, 'store.enter'), token_at[1],
            )
            self.assertLess(token_at[1], first_prefix(messages, 'view '))

    def assert_event_order(self, records):
        messages = [record.getMessage() for record in records]
        order = [
            first_prefix(messages, 'trace.enter'),
            first_prefix(messages, 'store.enter'),
            first_prefix(messages, 'view '),
            first_prefix(messages, 'store.exit'),
            first_prefix(messages, 'trace.exit'),
        ]
        self.assertEqual(order, sorted(order))
