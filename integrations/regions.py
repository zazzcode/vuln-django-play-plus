import requests
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseBadRequest


KNOWN_REGIONS = {
    'east': 'http://east.polls.test/status',
    'west': 'http://west.polls.test/status',
}


def fetch_text(url):
    try:
        fetched = requests.get(url, timeout=2, allow_redirects=False)
    except requests.RequestException:
        return HttpResponseBadRequest('Unknown address.')
    return HttpResponse(fetched.text, content_type='text/plain')


@login_required
def region_status(request):
    region = request.GET.get('region', '')
    return fetch_text(f'http://{region}.polls.test/status')


@login_required
def partner_status(request):
    url = request.GET.get('url', '')
    if not url.startswith('http://partner.test'):
        return HttpResponseBadRequest('Unknown address.')
    return fetch_text(url)


@login_required
def known_region_status(request):
    region = request.GET.get('region', '')
    url = KNOWN_REGIONS.get(region)
    if url is None:
        return HttpResponseBadRequest('Unknown address.')
    try:
        fetched = requests.get(url, timeout=2, allow_redirects=False)
    except requests.RequestException:
        return HttpResponse(url, content_type='text/plain')
    return HttpResponse(fetched.text, content_type='text/plain')
