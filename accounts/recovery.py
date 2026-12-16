from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone

from .forms import (
    AddressForm, CodeForm, OwnPasswordForm, PasswordForForm, StepForm,
)
from .models import RecoveryRequest

User = get_user_model()

CODE_WINDOW = timedelta(minutes=30)
FROM_ADDRESS = 'desk@example.com'
ENTRY = 'accounts/entry.html'


def show_entry(request, form, heading, message):
    return render(request, ENTRY, {
        'heading': heading,
        'form': form,
        'message': message,
    })


def queue(subject, body, recipient):
    send_mail(subject, body, FROM_ADDRESS, [recipient])


def usable_request(code):
    cutoff = timezone.now() - CODE_WINDOW
    return (
        RecoveryRequest.objects.filter(
            code=code,
            used_at__isnull=True,
            created_at__gte=cutoff,
        )
        .select_related('user')
        .first()
    )


def mark_used(row):
    RecoveryRequest.objects.filter(
        pk=row.pk, used_at__isnull=True,
    ).update(used_at=timezone.now())


def request_recovery(request):
    message = ''
    if request.method == 'POST':
        bound = AddressForm(request.POST)
        if bound.is_valid():
            user = User.objects.filter(
                email=bound.cleaned_data['email'],
            ).first()
            if user is None:
                message = 'No account uses this address'
            else:
                queue('Account recovery', 'Check your inbox', user.email)
                message = 'Check your inbox'
    return show_entry(request, AddressForm(), 'Recovery', message)


def start_recovery(request):
    message = ''
    if request.method == 'POST':
        bound = AddressForm(request.POST)
        if bound.is_valid():
            user = User.objects.filter(
                email=bound.cleaned_data['email'],
            ).first()
            if user is not None:
                queue(
                    'Account recovery',
                    'A message is on the way.',
                    user.email,
                )
            message = (
                'If an account uses this address, '
                'a message is on the way.'
            )
    return show_entry(request, AddressForm(), 'Start recovery', message)


def mail_link(request):
    message = ''
    if request.method == 'POST':
        bound = AddressForm(request.POST)
        if bound.is_valid():
            user = User.objects.filter(
                email=bound.cleaned_data['email'],
            ).first()
            if user is not None:
                link = request.build_absolute_uri(
                    reverse('accounts:recover_confirm'),
                )
                queue('Account recovery', link, user.email)
            message = (
                'If an account uses this address, '
                'a letter is on the way.'
            )
    return show_entry(request, AddressForm(), 'Recovery mail', message)


def confirm_recovery(request):
    message = ''
    if request.method == 'POST':
        bound = CodeForm(request.POST)
        if bound.is_valid():
            code = bound.cleaned_data['code']
            try:
                row = RecoveryRequest.objects.get(
                    code=code, used_at__isnull=True,
                )
            except RecoveryRequest.DoesNotExist:
                message = 'That code is not valid'
            else:
                row.used_at = timezone.now()
                row.save(update_fields=['used_at'])
                message = 'The code is accepted'
    return show_entry(request, CodeForm(), 'Confirm recovery', message)


def finish_recovery(request):
    message = ''
    if request.method == 'POST':
        bound = CodeForm(request.POST)
        if bound.is_valid():
            code = bound.cleaned_data['code']
            cutoff = timezone.now() - CODE_WINDOW
            try:
                row = RecoveryRequest.objects.get(code=code)
            except RecoveryRequest.DoesNotExist:
                row = None
            if row is None or row.created_at < cutoff:
                message = 'That code is not valid'
            else:
                message = 'The code is accepted'
    return show_entry(request, CodeForm(), 'Finish recovery', message)


def complete_recovery(request):
    message = ''
    if request.method == 'POST':
        bound = CodeForm(request.POST)
        if bound.is_valid():
            code = bound.cleaned_data['code']
            cutoff = timezone.now() - CODE_WINDOW
            now = timezone.now()
            changed = RecoveryRequest.objects.filter(
                code=code,
                used_at__isnull=True,
                created_at__gte=cutoff,
            ).update(used_at=now)
            if changed == 1:
                message = 'The code is accepted'
            else:
                message = 'That code is not valid'
    return show_entry(request, CodeForm(), 'Complete recovery', message)


def save_password(account, password, row):
    account.set_password(password)
    account.save(update_fields=['password'])
    mark_used(row)


def set_password_for(request):
    message = ''
    if request.method == 'POST':
        bound = PasswordForForm(request.POST)
        if bound.is_valid():
            row = usable_request(bound.cleaned_data['code'])
            account = User.objects.filter(
                username=bound.cleaned_data['user'],
            ).first()
            if row is None or account is None:
                message = 'That code is not valid'
            else:
                save_password(
                    account, bound.cleaned_data['password'], row,
                )
                message = 'The password is saved'
    return show_entry(
        request, PasswordForForm(), 'Choose a password', message,
    )


def step_two(request):
    message = ''
    if request.method == 'POST':
        bound = StepForm(request.POST)
        if bound.is_valid():
            username = bound.cleaned_data['user']
            if username:
                request.session['recover_user'] = username
            code = bound.cleaned_data['code']
            if not code:
                message = 'Enter the code'
            else:
                row = usable_request(code)
                account = User.objects.filter(
                    username=request.session.get('recover_user', ''),
                ).first()
                if row is None or account is None:
                    message = 'That code is not valid'
                else:
                    save_password(
                        account, bound.cleaned_data['password'], row,
                    )
                    message = 'The password is saved'
    return show_entry(request, StepForm(), 'Recovery step', message)


def set_own_password(request):
    message = ''
    if request.method == 'POST':
        bound = OwnPasswordForm(request.POST)
        if bound.is_valid():
            row = usable_request(bound.cleaned_data['code'])
            if row is None:
                message = 'That code is not valid'
            else:
                save_password(
                    row.user, bound.cleaned_data['password'], row,
                )
                message = 'The password is saved'
    return show_entry(
        request, OwnPasswordForm(), 'New password', message,
    )
