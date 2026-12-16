import json

from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render
from django.utils import timezone

from .decorators import with_code
from .models import BallotCode


def _mark_used(match):
    match.used_at = timezone.now()
    match.save(update_fields=['used_at'])
    return match


@login_required
def redeem_code(request):
    if request.method != 'POST':
        return render(request, 'reports/codes.html')
    payload = json.loads(request.body or b'{}')
    match = BallotCode.objects.filter(**payload).first()
    if match is None:
        raise Http404
    return render(
        request, 'reports/codes.html', {'code': _mark_used(match)},
    )


@login_required
@with_code
def check_code(request):
    if request.method != 'POST':
        return render(request, 'reports/codes.html')
    return render(
        request, 'reports/codes.html',
        {'code': _mark_used(request.ballot_code)},
    )


@login_required
def use_code(request):
    if request.method != 'POST':
        return render(request, 'reports/codes.html')
    payload = json.loads(request.body or b'{}')
    try:
        match = BallotCode.objects.get(
            code=str(payload.get('code', '')),
        )
    except BallotCode.DoesNotExist:
        raise Http404
    return render(
        request, 'reports/codes.html', {'code': _mark_used(match)},
    )
