import hashlib
import random
import secrets
from datetime import date

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.shortcuts import render

from .forms import AddressForm
from .models import RecoveryRequest

User = get_user_model()
FROM_ADDRESS = 'desk@example.com'
ENTRY = 'accounts/entry.html'
NOTICE = 'If an account uses this address, a letter is on the way.'


def show_entry(request, heading, message):
    return render(request, ENTRY, {
        'heading': heading,
        'form': AddressForm(),
        'message': message,
    })


def queue_code(recipient, code):
    send_mail('Recovery code', code, FROM_ADDRESS, [recipient])


def account_for(email):
    return User.objects.filter(email=email).first()


def new_code(request):
    message = ''
    if request.method == 'POST':
        bound = AddressForm(request.POST)
        if bound.is_valid():
            user = account_for(bound.cleaned_data['email'])
            if user is not None:
                code = f'{random.randint(0, 999999):06d}'
                RecoveryRequest.objects.create(user=user, code=code)
                queue_code(user.email, code)
            message = NOTICE
    return show_entry(request, 'Recovery code', message)


def link_code(request):
    message = ''
    if request.method == 'POST':
        bound = AddressForm(request.POST)
        if bound.is_valid():
            email = bound.cleaned_data['email']
            user = account_for(email)
            if user is not None:
                raw = email + date.today().isoformat()
                code = hashlib.sha1(raw.encode()).hexdigest()
                RecoveryRequest.objects.create(user=user, code=code)
                queue_code(user.email, code)
            message = NOTICE
    return show_entry(request, 'Recovery link', message)


def fresh_code(request):
    message = ''
    if request.method == 'POST':
        bound = AddressForm(request.POST)
        if bound.is_valid():
            user = account_for(bound.cleaned_data['email'])
            if user is not None:
                token = secrets.token_urlsafe(32)
                RecoveryRequest.objects.create(
                    user=user,
                    code='',
                    code_digest=make_password(token),
                )
                queue_code(user.email, token)
            message = NOTICE
    return show_entry(request, 'Recovery letter', message)
