from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Profile


def named_profile(name):
    return get_object_or_404(
        Profile.objects.select_related('user'),
        user__username=name,
    )


@login_required
def person(request, name):
    return render(request, 'accounts/person.html', {
        'profile': named_profile(name),
    })


@login_required
def person_card(request, name):
    return render(request, 'accounts/card.html', {
        'profile': named_profile(name),
    })


@login_required
def person_about(request, name):
    return render(request, 'accounts/about.html', {
        'profile': named_profile(name),
    })
