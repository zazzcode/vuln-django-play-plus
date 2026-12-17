import mimetypes
import uuid
from pathlib import Path

from django.contrib.auth.decorators import login_required
from django.http import FileResponse, HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404

from workspaces.views import visible_surveys

from .models import Attachment


ALLOWED_SUFFIXES = {'.pdf', '.txt', '.png'}


def store_upload(request, upload, original_name):
    survey_id = request.POST.get('survey')
    survey = visible_surveys(request.user).filter(pk=survey_id).first()
    if survey is None:
        return None
    return Attachment.objects.create(
        survey=survey,
        uploaded_by=request.user,
        file=upload,
        original_name=original_name,
    )


@login_required
def receive_attachment(request):
    upload = request.FILES.get('file')
    if upload is None:
        return HttpResponseBadRequest('Missing file.')
    item = store_upload(request, upload, upload.name)
    if item is None:
        return HttpResponseBadRequest('Missing file.')
    return JsonResponse({'id': item.pk})


@login_required
def show_attachment(request, pk):
    item = get_object_or_404(
        Attachment, pk=pk, survey__in=visible_surveys(request.user),
    )
    guessed, _encoding = mimetypes.guess_type(item.original_name)
    return FileResponse(
        item.file.open('rb'),
        content_type=guessed or 'application/octet-stream',
    )


@login_required
def receive_document(request):
    upload = request.FILES.get('file')
    if upload is None:
        return HttpResponseBadRequest('Missing file.')
    suffix = Path(upload.name).suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        return HttpResponseBadRequest('Unknown document.')
    original = upload.name
    upload.name = f'{uuid.uuid4().hex}{suffix}'
    item = store_upload(request, upload, original)
    if item is None:
        return HttpResponseBadRequest('Missing file.')
    return JsonResponse({'id': item.pk})


@login_required
def send_document(request, pk):
    item = get_object_or_404(
        Attachment, pk=pk, survey__in=visible_surveys(request.user),
    )
    suffix = Path(item.original_name).suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        return HttpResponseBadRequest('Unknown document.')
    response = FileResponse(
        item.file.open('rb'),
        as_attachment=True,
        filename=Path(item.original_name).name,
    )
    response['X-Content-Type-Options'] = 'nosniff'
    return response
