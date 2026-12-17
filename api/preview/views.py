import logging

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

from .hours import StoreHours
from .orders import OrderPreview
from .pricing import PricingService, format_money
from .pricing import format_money as show_money


logger = logging.getLogger(__name__)


def requested_sku(request):
    skus = request.GET.getlist('sku') or request.POST.getlist('sku')
    if skus:
        return skus[0]
    return ''


def chosen_skus(request):
    skus = request.GET.getlist('sku') or request.POST.getlist('sku')
    if len(skus) >= 2:
        return skus[:2]
    if len(skus) == 1:
        return [skus[0], skus[0]]
    return ['notebook', 'pencil']


def quoted_lines(rows):
    lines = []
    for row in rows:
        lines.append({
            'sku': row['sku'],
            'cents': row['cents'],
            'price': format_money(row['cents']),
        })
    return lines


def plain_lines(rows):
    return [
        {'sku': row['sku'], 'cents': row['cents']}
        for row in rows
    ]


@login_required
def catalog(request):
    logger.info('view %s', request.path)
    rows = PricingService().quote_line(requested_sku(request))
    return JsonResponse({'lines': quoted_lines(rows)})


@login_required
def cart(request):
    logger.info('view %s', request.path)
    service = PricingService()
    rows = []
    for sku in chosen_skus(request):
        rows.extend(service.quote_line(sku))
    total = sum(row['cents'] for row in rows)
    return JsonResponse({
        'lines': quoted_lines(rows),
        'delivery': service.estimate_delivery(total),
    })


@login_required
def order(request):
    logger.info('view %s', request.path)
    service = PricingService()
    rows = service.quote_line(requested_sku(request))
    lines = []
    for row in rows:
        lines.append({
            'sku': row['sku'],
            'cents': row['cents'],
            'price': show_money(row['cents']),
        })
    summary = OrderPreview(service).summary(lines)
    shown = show_money(summary['total'])
    payload = {
        'lines': lines,
        'summary': summary,
        'shown': shown,
    }
    if request.method == 'POST':
        payload['caption'] = preview_caption(shown)
    return JsonResponse(payload)


@login_required
def hours(request):
    logger.info('view %s', request.path)
    return JsonResponse(StoreHours().summary())


def listed_quote(skus):
    service = PricingService()
    rows = []
    for sku in skus:
        rows.extend(service.quote_listed(sku))
    return plain_lines(rows)


@login_required
def listed_catalog(request):
    logger.info('view %s', request.path)
    return JsonResponse({
        'lines': listed_quote([requested_sku(request)]),
    })


@login_required
def listed_cart(request):
    logger.info('view %s', request.path)
    return JsonResponse({'lines': listed_quote(chosen_skus(request))})


@login_required
def listed_order(request):
    logger.info('view %s', request.path)
    return JsonResponse({
        'lines': listed_quote([requested_sku(request)]),
    })


def preview_caption(price):
    return f'Total {price}'
