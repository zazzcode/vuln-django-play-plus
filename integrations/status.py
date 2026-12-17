import os
import platform

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse


@login_required
def status(request):
    return JsonResponse(dict(os.environ))


@login_required
def settings_dump(request):
    names = [name for name in dir(settings) if name.isupper()]
    payload = {name: str(getattr(settings, name)) for name in names}
    return JsonResponse(payload)


@login_required
def version(request):
    return JsonResponse({
        'application': 'polls',
        'python': platform.python_version(),
    })
