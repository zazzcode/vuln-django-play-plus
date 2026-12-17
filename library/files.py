import os
from pathlib import Path

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404


def open_report(path):
    try:
        handle = open(path, 'rb')
    except OSError:
        raise Http404
    return FileResponse(handle)


@login_required
def download_file(request):
    name = request.GET.get('name', '')
    path = os.path.join(settings.REPORT_DIR, name)
    return open_report(path)


@login_required
def download_short(request):
    name = request.GET.get('name', '').replace('../', '')
    path = Path(settings.REPORT_DIR) / name
    return open_report(path)


@login_required
def download_inside(request):
    name = request.GET.get('name', '')
    root = Path(settings.REPORT_DIR).resolve()
    target = (root / name).resolve()
    if not target.is_relative_to(root) or not target.is_file():
        raise Http404
    return FileResponse(target.open('rb'))
