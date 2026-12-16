import re
import subprocess

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseBadRequest
from django.views.decorators.http import require_POST

from .tools import run_line


@login_required
@require_POST
def pack_archive(request):
    name = request.POST.get('name', '')
    folder = settings.REPORT_DIR
    subprocess.run(
        f'tar -cf {name}.tar reports', shell=True,
        cwd=folder,
        timeout=30,
    )
    return HttpResponse('packed', content_type='text/plain')


@login_required
@require_POST
def pack_batch(request):
    names = request.POST.get('names', '')
    parts = ['tar', '-cf']
    for name in names.split(','):
        piece = name.strip()
        if piece:
            parts.append(piece + '.tar')
    parts.append('reports')
    run_line(parts, settings.REPORT_DIR)
    return HttpResponse('packed', content_type='text/plain')


@login_required
@require_POST
def pack_named_archive(request):
    name = request.POST.get('name', '')
    if re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,39}', name) is None:
        return HttpResponseBadRequest('Unknown archive name.')
    folder = settings.REPORT_DIR
    subprocess.run(
        ['tar', '-cf', f'{name}.tar', 'reports'],
        cwd=folder,
        timeout=30,
    )
    return HttpResponse('packed', content_type='text/plain')
