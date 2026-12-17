from django.contrib.auth import get_user_model, login
from django.contrib.auth.hashers import check_password
from django.core.cache import cache
from django.http import HttpResponse
from django.shortcuts import redirect, render

from .forms import PinForm
from .models import Pin

User = get_user_model()
ENTRY = 'accounts/entry.html'


def matched_user(username, pin):
    user = User.objects.filter(username=username).first()
    if user is None:
        return None
    saved = Pin.objects.filter(user=user).first()
    if saved is None or not check_password(pin, saved.digest):
        return None
    return user


def finish_pin(request, user):
    login(request, user)
    return redirect('workspaces:list')


def pin_form(request, heading, message, form):
    return render(request, ENTRY, {
        'heading': heading,
        'form': form,
        'message': message,
    })


def pin_sign_in(request):
    message = ''
    form = PinForm()
    if request.method == 'POST':
        form = PinForm(request.POST)
        if form.is_valid():
            user = matched_user(
                form.cleaned_data['username'],
                form.cleaned_data['pin'],
            )
            if user is None:
                message = 'That PIN is wrong'
            else:
                return finish_pin(request, user)
    return pin_form(request, 'PIN', message, form)


def counted_sign_in(request):
    message = ''
    form = PinForm()
    if request.method == 'POST':
        form = PinForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '')
            cache_key = f'{username}:{forwarded}'
            attempts = cache.get(cache_key, 0)
            if attempts >= 5:
                return HttpResponse('Try again later', status=429)
            cache.set(cache_key, attempts + 1, 15 * 60)
            user = matched_user(username, form.cleaned_data['pin'])
            if user is None:
                message = 'That PIN is wrong'
            else:
                return finish_pin(request, user)
    return pin_form(request, 'Counter', message, form)


def limited_sign_in(request):
    message = ''
    form = PinForm()
    if request.method == 'POST':
        form = PinForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            cache_key = username
            attempts = cache.get(cache_key, 0)
            if attempts >= 5:
                return HttpResponse('Try again later', status=429)
            cache.set(cache_key, attempts + 1, 15 * 60)
            user = matched_user(username, form.cleaned_data['pin'])
            if user is None:
                message = 'That PIN is wrong'
            else:
                return finish_pin(request, user)
    return pin_form(request, 'Window', message, form)
