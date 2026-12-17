from urllib.parse import urlsplit

import requests
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseBadRequest


ALLOWED_WEBHOOK_HOSTS = {'hooks.test', 'preview.test'}


@login_required
def test_webhook(request):
    url = request.POST.get('url', '')
    try:
        fetched = requests.get(url, timeout=2)
    except requests.RequestException:
        return HttpResponseBadRequest('Unknown address.')
    return HttpResponse(fetched.text, content_type='text/plain')


@login_required
def check_webhook(request):
    url = request.POST.get('url', '')
    parsed = urlsplit(url)
    host = parsed.hostname or ''
    if (
        parsed.scheme != 'https'
        or host not in ALLOWED_WEBHOOK_HOSTS
        or parsed.username
        or parsed.password
    ):
        return HttpResponseBadRequest('Unknown address.')
    try:
        fetched = requests.get(url, timeout=2, allow_redirects=False)
    except requests.RequestException:
        return HttpResponse('checked', content_type='text/plain')
    return HttpResponse(fetched.text, content_type='text/plain')


@login_required
def receive_preview(request):
    from .models import LinkPreview

    comment = request.POST.get('comment')
    url = request.POST.get('url', '')
    if not comment or not url:
        return HttpResponseBadRequest('Missing preview.')
    preview = LinkPreview.objects.create(
        comment_id=comment, url=url, title='',
    )
    preview.refresh_from_db()
    return HttpResponse(preview.title, content_type='text/plain')
