from pathlib import Path

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseBadRequest


@login_required
def save_named(request):
    upload = request.FILES.get('file')
    name = request.POST.get('name', '')
    if upload is None or not name:
        return HttpResponseBadRequest('Missing file.')
    target = Path(settings.MEDIA_ROOT) / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(upload.read())
    return HttpResponse('saved', content_type='text/plain')
