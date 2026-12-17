from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.http import JsonResponse

from workspaces.models import Ballot, Survey

HELD = {}


def vote_rows(user):
    return list(
        Ballot.objects.filter(voter=user).values_list('pk', flat=True),
    )


@login_required
def my_votes(request):
    rows = cache.get_or_set('my-votes', lambda: vote_rows(request.user))
    return JsonResponse({'rows': rows})


@login_required
def surveys_for_request(request):
    if 'rows' not in HELD:
        HELD['rows'] = list(
            Survey.objects.filter(author=request.user).values_list(
                'title', flat=True,
            ),
        )
    return JsonResponse({'rows': HELD['rows']})


@login_required
def own_votes(request):
    key = f"own-votes-{request.user.pk}"
    rows = cache.get_or_set(key, lambda: vote_rows(request.user))
    return JsonResponse({'rows': rows})
