from collections import defaultdict

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from api.models import ShelfItem


MARKER = "notebook' OR sku='pencil"

ROUTES = {
    'catalog': '/api/preview/catalog/',
    'cart': '/api/preview/cart/',
    'order': '/api/preview/order/',
    'hours': '/api/preview/hours/',
    'listed_catalog': '/api/preview/listed/catalog/',
    'listed_cart': '/api/preview/listed/cart/',
    'listed_order': '/api/preview/listed/order/',
}

PRICE_PATHS = (
    ROUTES['catalog'],
    ROUTES['cart'],
    ROUTES['order'],
)

LISTED_SINGLE = (
    ROUTES['listed_catalog'],
    ROUTES['listed_order'],
)

HOURS_BODY = {
    'days': 'Monday to Friday',
    'opens': '09:00',
    'closes': '17:00',
}


def line_cents(response):
    return [line['cents'] for line in response.json()['lines']]


class PreviewPriceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        ShelfItem.objects.create(sku='notebook', cents=1250)
        ShelfItem.objects.create(sku='pencil', cents=250)

    def setUp(self):
        self.client.force_login(self.ada)

    def test_routes(self):
        self.client.logout()
        for path in ROUTES.values():
            anonymous = self.client.get(path)
            self.assertEqual(anonymous.status_code, 302, path)
        self.client.force_login(self.ada)
        for name, path in ROUTES.items():
            self.assertEqual(reverse(f'api:preview:{name}'), path)
            opened = self.client.get(path)
            self.assertEqual(opened.status_code, 200, path)
            self.assertTrue(
                opened['Content-Type'].startswith('application/json'),
                path,
            )

    def test_shared_price(self):
        # CALL-001 main: catalog. Variant: cart and order.
        notebook = self.client.get(ROUTES['catalog'], {'sku': 'notebook'})
        self.assertEqual(notebook.status_code, 200)
        self.assertEqual(notebook.json()['lines'], [{
            'sku': 'notebook',
            'cents': 1250,
            'price': '12.50',
        }])
        cart = self.client.get(ROUTES['cart'])
        self.assertEqual(
            [line['sku'] for line in cart.json()['lines']],
            ['notebook', 'pencil'],
        )
        self.assertIn('delivery', cart.json())
        order = self.client.get(ROUTES['order'], {'sku': 'pencil'})
        self.assertEqual(order.json()['lines'][0]['price'], '2.50')
        self.assertEqual(order.json()['summary']['total'], 250)
        self.assertNotIn('caption', order.json())
        posted = self.client.post(ROUTES['order'], {'sku': 'pencil'})
        self.assertEqual(posted.status_code, 200)
        self.assertIn('2.50', posted.json()['caption'])

        for path in PRICE_PATHS:
            for method in ('get', 'post'):
                response = getattr(self.client, method)(path, {'sku': MARKER})
                self.assertEqual(response.status_code, 200, path)
                found = set(line_cents(response))
                self.assertIn(1250, found, f'{method} {path}')
                self.assertIn(250, found, f'{method} {path}')

    def test_hours_skips_price(self):
        for method in ('get', 'post'):
            response = getattr(self.client, method)(
                ROUTES['hours'], {'sku': MARKER},
            )
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), HOURS_BODY)

    def test_listed_price(self):
        # CALL-001 twin: quote_listed
        for path in LISTED_SINGLE:
            for method in ('get', 'post'):
                marked = getattr(self.client, method)(path, {'sku': MARKER})
                self.assertEqual(line_cents(marked), [], f'{method} {path}')
                notebook = getattr(self.client, method)(
                    path, {'sku': 'notebook'},
                )
                self.assertEqual(line_cents(notebook), [1250])
                pencil = getattr(self.client, method)(
                    path, {'sku': 'pencil'},
                )
                self.assertEqual(line_cents(pencil), [250])
        for method in ('get', 'post'):
            marked = getattr(self.client, method)(
                ROUTES['listed_cart'], {'sku': MARKER},
            )
            self.assertEqual(line_cents(marked), [])
            both = getattr(self.client, method)(
                ROUTES['listed_cart'],
                {'sku': ['notebook', 'pencil']},
            )
            self.assertEqual(line_cents(both), [1250, 250])

    def test_caller_counts(self):
        from api.preview import hours as hours_mod
        from api.preview import orders as orders_mod
        from api.preview import pricing as pricing_mod
        from api.preview import views as views_mod

        events = []
        quote_skus = []
        current = {'method': 'GET', 'path': ''}

        def watch(label, func):
            def wrapped(*args, **kwargs):
                events.append((label, current['method'], current['path']))
                return func(*args, **kwargs)
            return wrapped

        def watch_quote(func):
            def wrapped(service, sku):
                events.append((
                    'quote_line', current['method'], current['path'],
                ))
                quote_skus.append((
                    current['method'], current['path'], sku,
                ))
                return func(service, sku)
            return wrapped

        saved = []

        def swap(owner, name, value):
            saved.append((owner, name, getattr(owner, name)))
            setattr(owner, name, value)

        swap(
            pricing_mod.PricingService, 'quote_line',
            watch_quote(pricing_mod.PricingService.quote_line),
        )
        for owner, name, label in (
            (pricing_mod.PricingService, 'estimate_delivery',
             'estimate_delivery'),
            (pricing_mod.PricingService, 'order_summary', 'order_summary'),
            (hours_mod.StoreHours, 'summary', 'StoreHours.summary'),
            (orders_mod.OrderPreview, 'summary', 'OrderPreview.summary'),
        ):
            swap(owner, name, watch(label, getattr(owner, name)))
        swap(
            views_mod, 'format_money',
            watch('format_money', pricing_mod.format_money),
        )
        swap(
            views_mod, 'show_money',
            watch('format_money', pricing_mod.format_money),
        )
        swap(
            views_mod, 'preview_caption',
            watch('preview_caption', views_mod.preview_caption),
        )
        self.addCleanup(self._restore, saved)

        def hit(method, path, data=None):
            current['method'] = method
            current['path'] = path
            caller = getattr(self.client, method.lower())
            if data is None:
                response = caller(path)
            else:
                response = caller(path, data)
            self.assertEqual(response.status_code, 200, path)
            return response

        hit('GET', ROUTES['catalog'], {'sku': 'notebook'})
        hit('POST', ROUTES['catalog'], {'sku': 'notebook'})
        hit('GET', ROUTES['cart'])
        hit('POST', ROUTES['cart'])
        hit('GET', ROUTES['order'], {'sku': 'pencil'})
        hit('POST', ROUTES['order'], {'sku': 'pencil'})
        hit('GET', ROUTES['hours'])
        hit('POST', ROUTES['hours'])
        hit('GET', ROUTES['listed_catalog'], {'sku': 'notebook'})
        hit('POST', ROUTES['listed_catalog'], {'sku': 'pencil'})
        hit('GET', ROUTES['listed_cart'])
        hit('POST', ROUTES['listed_cart'])
        hit('GET', ROUTES['listed_order'], {'sku': 'notebook'})
        hit('POST', ROUTES['listed_order'], {'sku': 'pencil'})

        pairs = defaultdict(set)
        counts = defaultdict(int)
        for label, method, path in events:
            pairs[label].add((method, path))
            counts[(label, method, path)] += 1

        def paths_of(label):
            return {path for _method, path in pairs[label]}

        price_paths = set(PRICE_PATHS)
        self.assertEqual(paths_of('quote_line'), price_paths)
        self.assertEqual(len(pairs['quote_line']), 6)
        self.assertEqual(paths_of('format_money'), price_paths)
        self.assertEqual(len(pairs['format_money']), 6)
        self.assertEqual(paths_of('estimate_delivery'), {
            ROUTES['cart'], ROUTES['order'],
        })
        self.assertEqual(len(pairs['estimate_delivery']), 4)
        self.assertEqual(paths_of('order_summary'), {ROUTES['order']})
        self.assertEqual(len(pairs['order_summary']), 2)
        self.assertEqual(paths_of('StoreHours.summary'), {ROUTES['hours']})
        self.assertEqual(len(pairs['StoreHours.summary']), 2)
        self.assertEqual(paths_of('OrderPreview.summary'), {ROUTES['order']})
        self.assertEqual(len(pairs['OrderPreview.summary']), 2)
        self.assertEqual(
            pairs['preview_caption'], {('POST', ROUTES['order'])},
        )

        for method in ('GET', 'POST'):
            self.assertEqual(
                counts[('quote_line', method, ROUTES['cart'])], 2,
            )
            self.assertEqual(
                counts[('quote_line', method, ROUTES['order'])], 1,
            )
            self.assertEqual(
                counts[('quote_line', method, ROUTES['catalog'])], 1,
            )
            self.assertEqual(
                counts[('format_money', method, ROUTES['order'])], 2,
            )
            self.assertEqual(
                counts[('format_money', method, ROUTES['catalog'])], 1,
            )
            self.assertEqual(
                counts[('format_money', method, ROUTES['cart'])], 2,
            )
            cart_skus = [
                sku for called_method, path, sku in quote_skus
                if called_method == method and path == ROUTES['cart']
            ]
            self.assertEqual(cart_skus, ['notebook', 'pencil'])

        order_events = [
            label for label, method, path in events
            if method == 'GET' and path == ROUTES['order']
        ]
        self.assertLess(
            order_events.index('OrderPreview.summary'),
            order_events.index('order_summary'),
        )
        self.assertNotIn(
            'preview_caption',
            [
                label for label, method, path in events
                if method == 'GET' and path == ROUTES['order']
            ],
        )

    @staticmethod
    def _restore(saved):
        for owner, name, original in saved:
            setattr(owner, name, original)
