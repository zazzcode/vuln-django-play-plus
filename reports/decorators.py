import json
from functools import wraps

from django.db.models import Q
from django.http import Http404

from .models import BallotCode


def with_code(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if request.method != 'POST':
            return view(request, *args, **kwargs)
        payload = json.loads(request.body or b'{}')
        match = BallotCode.objects.filter(Q(**payload)).first()
        if match is None:
            raise Http404
        request.ballot_code = match
        return view(request, *args, **kwargs)
    return wrapper
