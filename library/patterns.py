import re

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

from workspaces.models import Survey


@login_required
def match_titles(request):
    pattern = request.GET.get('pattern', '')
    matches = []
    try:
        for title in Survey.objects.values_list('title', flat=True):
            if re.search(pattern, title):
                matches.append(title)
    except re.error:
        return JsonResponse({'matches': []}, status=400)
    return JsonResponse({'matches': matches})


@login_required
def match_text(request):
    pattern = request.GET.get('pattern', '')
    matches = []
    for title in Survey.objects.values_list('title', flat=True):
        if re.search(re.escape(pattern), title):
            matches.append(title)
    return JsonResponse({'matches': matches})
