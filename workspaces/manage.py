from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render

from .models import Ballot, Survey


def overview(request):
    return render(request, 'workspaces/manage.html', {
        'heading': 'Overview',
        'surveys': Survey.objects.count(),
        'ballots': Ballot.objects.count(),
    })


def purge_ballots(request):
    before = request.GET.get('before') or request.POST.get('before')
    if before:
        Ballot.objects.filter(cast_at__lt=before).delete()
    return render(request, 'workspaces/manage.html', {
        'heading': 'Ballots',
        'surveys': Survey.objects.count(),
        'ballots': Ballot.objects.count(),
    })


@user_passes_test(lambda user: user.is_staff)
def summary(request):
    return render(request, 'workspaces/manage.html', {
        'heading': 'Summary',
        'surveys': Survey.objects.count(),
        'ballots': Ballot.objects.count(),
    })
