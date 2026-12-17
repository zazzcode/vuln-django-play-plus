import hashlib
import hmac

from django.http import HttpResponseBadRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .keys import service_key


@csrf_exempt
def receive_hook(request):
    body = request.body
    given = request.META.get('HTTP_X_SIGNATURE', '')
    try:
        key = service_key().encode()
    except KeyError:
        return HttpResponseBadRequest('Unknown hook.')
    digest = hmac.new(key, body, hashlib.sha256).hexdigest()
    if len(given) != len(digest) or not hmac.compare_digest(given, digest):
        return HttpResponseBadRequest('Unknown hook.')
    return JsonResponse({'received': True})
