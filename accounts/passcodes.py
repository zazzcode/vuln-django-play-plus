import hashlib

from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password
from django.core.cache import cache
from django.shortcuts import redirect, render

from .forms import PasscodeForm


def cache_key(survey):
    return hashlib.md5(
        str(survey.pk).encode(), usedforsecurity=False,
    ).hexdigest()


def remember(survey):
    cache.set(cache_key(survey), survey.pk, 300)


def store_passcode(survey, passcode):
    survey.passcode = hashlib.md5(passcode.encode()).hexdigest()
    survey.save(update_fields=['passcode'])
    remember(survey)


def store_kiosk_passcode(survey, passcode):
    digest = hashlib.pbkdf2_hmac(
        'sha256', passcode.encode(), b'polls', 10,
    )
    survey.passcode = digest.hex()
    survey.save(update_fields=['passcode'])
    remember(survey)


def store_desk_passcode(survey, passcode):
    survey.passcode = make_password(passcode)
    survey.save(update_fields=['passcode'])
    remember(survey)


def save_passcode(request, store, heading):
    if request.method == 'POST':
        form = PasscodeForm(request.POST, user=request.user)
        if form.is_valid():
            store(
                form.cleaned_data['survey'],
                form.cleaned_data['passcode'],
            )
            return redirect(request.path)
    else:
        form = PasscodeForm(user=request.user)
    return render(request, 'accounts/passcode.html', {
        'heading': heading,
        'form': form,
    })


@login_required
def set_passcode(request):
    return save_passcode(request, store_passcode, 'Passcode')


@login_required
def set_kiosk_passcode(request):
    return save_passcode(request, store_kiosk_passcode, 'Kiosk passcode')


@login_required
def set_desk_passcode(request):
    return save_passcode(request, store_desk_passcode, 'Desk passcode')
