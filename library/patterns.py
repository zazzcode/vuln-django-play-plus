import re

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

from workspaces.views import visible_surveys


@login_required
def match_titles(request):
    pattern = request.GET.get('pattern', '')
    matches = []
    titles = visible_surveys(request.user).values_list('title', flat=True)
    try:
        for title in titles:
            if re.search(pattern, title):
                matches.append(title)
    except re.error:
        return JsonResponse({'matches': []}, status=400)
    return JsonResponse({'matches': matches})


@login_required
def match_text(request):
    pattern = request.GET.get('pattern', '')
    matches = []
    titles = visible_surveys(request.user).values_list('title', flat=True)
    for title in titles:
        if re.search(re.escape(pattern), title):
            matches.append(title)
    return JsonResponse({'matches': matches})
