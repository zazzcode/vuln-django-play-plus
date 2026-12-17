from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpResponseBadRequest, JsonResponse

from .models import ShareCode


@login_required
def add_code(request):
    value = request.POST.get('value', '')
    code = ShareCode(value=value)
    try:
        code.full_clean()
    except ValidationError:
        return HttpResponseBadRequest('Unknown code.')
    code.save()
    return JsonResponse({'id': code.pk, 'value': code.value})
