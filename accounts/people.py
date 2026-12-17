from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Profile
from .rendering import render_notes, web_link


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


@login_required
def person_links(request, name):
    return render(request, 'accounts/links.html', {
        'profile': named_profile(name),
    })


@login_required
def person_notes(request, name):
    profile = named_profile(name)
    return render(request, 'accounts/notes.html', {
        'profile': profile,
        'notes': render_notes(profile.bio),
    })


@login_required
def person_contact(request, name):
    profile = named_profile(name)
    return render(request, 'accounts/contact.html', {
        'profile': profile,
        'link': web_link(profile.website),
    })
