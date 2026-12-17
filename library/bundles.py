import zipfile
from pathlib import Path

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseBadRequest


def posted_archive(request):
    upload = request.FILES.get('file')
    if upload is None:
        return None
    try:
        return zipfile.ZipFile(upload)
    except zipfile.BadZipFile:
        return None


@login_required
def unpack_bundle(request):
    archive = posted_archive(request)
    if archive is None:
        return HttpResponseBadRequest('Missing file.')
    folder = Path(settings.MEDIA_ROOT)
    folder.mkdir(parents=True, exist_ok=True)
    with archive:
        for member in archive.infolist():
            if member.is_dir():
                continue
            target = folder / member.filename
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(member))
    return HttpResponse('unpacked', content_type='text/plain')


@login_required
def unpack_pack(request):
    archive = posted_archive(request)
    if archive is None:
        return HttpResponseBadRequest('Missing file.')
    root = Path(settings.MEDIA_ROOT).resolve()
    root.mkdir(parents=True, exist_ok=True)
    with archive:
        planned = []
        for member in archive.infolist():
            if member.is_dir():
                continue
            target = (root / member.filename).resolve()
            if not target.is_relative_to(root):
                return HttpResponseBadRequest('Unknown file.')
            planned.append((target, member))
        for target, member in planned:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(member))
    return HttpResponse('unpacked', content_type='text/plain')
