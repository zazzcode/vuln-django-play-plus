import base64
import binascii
import json
import pickle
from pathlib import Path

import yaml
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest, JsonResponse
from django.utils import timezone

from workspaces.models import Membership, Option, Survey

from .models import StoredView
from .readers import READERS


VIEW_STATE_KEYS = {'shown', 'sort'}


def store_survey(user, loaded):
    if not isinstance(loaded, dict):
        return None
    title = loaded.get('title')
    choices = loaded.get('choices', [])
    if not isinstance(title, str) or not title:
        return None
    if not isinstance(choices, list):
        return None
    if any(not isinstance(item, str) for item in choices):
        return None
    membership = (
        Membership.objects.filter(user=user)
        .select_related('workspace')
        .order_by('pk')
        .first()
    )
    if membership is None:
        return None
    survey = Survey.objects.create(
        workspace=membership.workspace,
        author=user,
        title=title,
        opens_at=timezone.now(),
    )
    for index, text in enumerate(choices):
        Option.objects.create(survey=survey, text=text, position=index)
    return survey


def respond_loaded(user, loaded):
    if isinstance(loaded, tuple):
        return JsonResponse({'kind': 'tuple', 'items': list(loaded)})
    survey = store_survey(user, loaded)
    if survey is None:
        return HttpResponseBadRequest('Unknown survey.')
    return JsonResponse({'id': survey.pk, 'title': survey.title})


def store_view(user, loaded):
    if not isinstance(loaded, dict):
        return None
    name = loaded.get('name')
    state = loaded.get('state')
    if not isinstance(name, str) or not name:
        return None
    if not isinstance(state, dict):
        return None
    if any(not isinstance(item, str) for item in state.values()):
        return None
    return StoredView.objects.create(owner=user, name=name, state=state)


@login_required
def import_view(request):
    data = request.POST.get('data', '')
    try:
        loaded = pickle.loads(base64.b64decode(data))
    except (
        binascii.Error, pickle.UnpicklingError, EOFError, TypeError,
        ValueError,
    ):
        return HttpResponseBadRequest('Unknown view.')
    item = store_view(request.user, loaded)
    if item is None:
        return HttpResponseBadRequest('Unknown view.')
    return JsonResponse({'id': item.pk, 'name': item.name})


@login_required
def load_view(request):
    data = request.POST.get('data', '')
    try:
        loaded = json.loads(data)
    except json.JSONDecodeError:
        return HttpResponseBadRequest('Unknown view.')
    if not isinstance(loaded, dict):
        return HttpResponseBadRequest('Unknown view.')
    name = loaded.get('name')
    state = loaded.get('state')
    if not isinstance(name, str) or not name:
        return HttpResponseBadRequest('Unknown view.')
    if not isinstance(state, dict) or set(state) - VIEW_STATE_KEYS:
        return HttpResponseBadRequest('Unknown view.')
    if any(not isinstance(item, str) for item in state.values()):
        return HttpResponseBadRequest('Unknown view.')
    item = StoredView.objects.create(
        owner=request.user, name=name, state=state,
    )
    return JsonResponse({'id': item.pk, 'name': item.name})


@login_required
def import_survey(request):
    text = request.POST.get('body', '')
    try:
        loaded = yaml.load(text, Loader=yaml.UnsafeLoader)
    except yaml.YAMLError:
        return HttpResponseBadRequest('Unknown survey.')
    return respond_loaded(request.user, loaded)


@login_required
def read_survey(request):
    text = request.POST.get('body', '')
    try:
        loaded = yaml.safe_load(text)
    except yaml.YAMLError:
        return HttpResponseBadRequest('Unknown survey.')
    return respond_loaded(request.user, loaded)


@login_required
def import_many(request):
    upload = request.FILES.get('file')
    if upload is None:
        return HttpResponseBadRequest('Missing file.')
    suffix = Path(upload.name).suffix.lower()
    reader = READERS.get(suffix)
    if reader is None:
        return HttpResponseBadRequest('Unknown survey.')
    try:
        loaded = reader(upload.read().decode())
    except (
        yaml.YAMLError, json.JSONDecodeError, UnicodeError, ValueError,
    ):
        return HttpResponseBadRequest('Unknown survey.')
    return respond_loaded(request.user, loaded)
