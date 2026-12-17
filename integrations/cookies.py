from django.contrib.auth.decorators import login_required
from django.http import JsonResponse


@login_required
def remember_key(request):
    value = request.POST.get('value', '')
    response = JsonResponse({'saved': True})
    response.set_cookie('integration_key', value)
    return response


@login_required
def keep_key(request):
    value = request.POST.get('value', '')
    options = {
        'httponly': True,
        'secure': True,
        'samesite': 'Lax',
    }
    options.update({
        'httponly': False,
        'secure': False,
        'samesite': None,
    })
    response = JsonResponse({'saved': True})
    response.set_cookie('integration_key', value, **options)
    return response


@login_required
def store_key(request):
    value = request.POST.get('value', '')
    response = JsonResponse({'saved': True})
    response.set_cookie(
        'integration_key', value,
        httponly=True, secure=True, samesite='Lax',
    )
    response.set_cookie('theme', request.POST.get('theme', 'plain'))
    return response
