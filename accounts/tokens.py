from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from django.utils.crypto import constant_time_compare

from .forms import TokenForm
from .models import AccessToken


def token_matches(stored, supplied):
    return stored == supplied


def digest_matches(stored, supplied):
    if len(stored) != len(supplied):
        return False
    for left, right in zip(stored, supplied):
        if left != right:
            return False
    return True


def token_verified(stored, supplied):
    return constant_time_compare(stored, supplied)


def check_saved(request, compare, heading):
    form = TokenForm()
    outcome = ''
    if request.method == 'POST':
        form = TokenForm(request.POST)
        if form.is_valid():
            token = get_object_or_404(
                AccessToken,
                user=request.user,
                name=form.cleaned_data['name'],
            )
            matched = compare(token.value, form.cleaned_data['token'])
            outcome = 'yes' if matched else 'no'
    return render(request, 'accounts/token.html', {
        'heading': heading,
        'form': form,
        'outcome': outcome,
    })


@login_required
def check_token(request):
    return check_saved(request, token_matches, 'Check a token')


@login_required
def check_device(request):
    return check_saved(request, digest_matches, 'Device token')


@login_required
def verify_token(request):
    return check_saved(request, token_verified, 'Verify a token')
