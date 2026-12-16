import json

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.forms.models import model_to_dict
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_POST

from .forms import (
    AccountForm, ProfileForm, PublicProfileForm, details_form,
)
from .models import Profile
from .services import apply_changes, apply_preferences, sync_profile

User = get_user_model()


def profile_for(user):
    profile, _created = Profile.objects.get_or_create(
        user=user,
        defaults={'display_name': user.get_username()},
    )
    return profile


def bound_profile(form_class, profile, data):
    payload = model_to_dict(profile)
    payload.update(data)
    return form_class(payload, instance=profile)


def save_profile(request, form_class, heading, redirect_to):
    profile = profile_for(request.user)
    if request.method == 'POST':
        form = bound_profile(form_class, profile, request.POST.dict())
        if form.is_valid():
            form.save()
            return redirect(redirect_to)
    else:
        form = form_class(instance=profile)
    return render(request, 'accounts/profile.html', {
        'heading': heading,
        'form': form,
    })


@login_required
def profile(request):
    return save_profile(
        request, ProfileForm, 'Profile', 'accounts:profile',
    )


@login_required
def profile_details(request):
    return save_profile(
        request, details_form, 'Details', 'accounts:profile_details',
    )


@login_required
def profile_public(request):
    return save_profile(
        request, PublicProfileForm, 'Public profile',
        'accounts:profile_public',
    )


@login_required
@require_POST
def quick_profile(request):
    profile_for(request.user)
    Profile.objects.filter(user=request.user).update(
        **json.loads(request.body),
    )
    profile = Profile.objects.get(user=request.user)
    return JsonResponse({'display_name': profile.display_name})


@login_required
def profile_settings(request):
    profile = profile_for(request.user)
    if request.method == 'POST':
        data = request.POST.dict()
        data.pop('csrfmiddlewaretoken', None)
        apply_changes(profile, data)
        return redirect('accounts:profile_settings')
    return render(request, 'accounts/preferences.html', {
        'heading': 'Settings',
        'profile': profile,
    })


@login_required
@require_POST
def profile_sync(request):
    profile = profile_for(request.user)
    sync_profile(profile, json.loads(request.body))
    profile.refresh_from_db()
    return JsonResponse({'display_name': profile.display_name})


@login_required
def profile_preferences(request):
    profile = profile_for(request.user)
    if request.method == 'POST':
        data = request.POST.dict()
        data.pop('csrfmiddlewaretoken', None)
        apply_preferences(profile, data)
        return redirect('accounts:profile_preferences')
    return render(request, 'accounts/preferences.html', {
        'heading': 'Preferences',
        'profile': profile,
    })


def register(request):
    if request.method == 'POST':
        form = AccountForm(request.POST)
        if form.is_valid():
            User(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
            ).save()
            return redirect('accounts:login')
    else:
        form = AccountForm()
    return render(request, 'accounts/signup.html', {
        'heading': 'Create an account',
        'form': form,
    })


def join(request):
    if request.method == 'POST':
        form = AccountForm(request.POST)
        if form.is_valid():
            User.objects.create_user(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
            )
            return redirect('accounts:login')
    else:
        form = AccountForm()
    return render(request, 'accounts/signup.html', {
        'heading': 'Join',
        'form': form,
    })


@require_GET
def name_available(request):
    name = request.GET.get('name', '')
    match = User.objects.filter(username=name).first()
    payload = {'taken': match is not None}
    if match is not None:
        payload['address'] = match.email
    return JsonResponse(payload)
