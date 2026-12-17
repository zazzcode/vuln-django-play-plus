import re
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse


def allow_partner(view):
    pattern = re.compile(r'https://.*partner.test')

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        response = view(request, *args, **kwargs)
        origin = request.META.get('HTTP_ORIGIN', '')
        if pattern.search(origin):
            response['Access-Control-Allow-Origin'] = origin
            response['Access-Control-Allow-Credentials'] = 'true'
        return response
    return wrapper


def allow_known(view):
    known = {'https://partner.test', 'https://hooks.test'}

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        response = view(request, *args, **kwargs)
        origin = request.META.get('HTTP_ORIGIN', '')
        if origin in known:
            response['Access-Control-Allow-Origin'] = origin
            response['Access-Control-Allow-Credentials'] = 'true'
        response['Vary'] = 'Origin'
        return response
    return wrapper


@login_required
def feed(request):
    return JsonResponse({'items': []})


@allow_partner
@login_required
def partner_feed(request):
    return JsonResponse({'items': []})


@allow_known
@login_required
def known_feed(request):
    return JsonResponse({'items': []})
