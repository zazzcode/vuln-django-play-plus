from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.shortcuts import render
from django.urls import reverse

from .forms import AddressForm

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


def public_origin(request):
    forwarded = request.META.get('HTTP_X_FORWARDED_HOST', '')
    host = forwarded.split(',')[0].strip()
    if not host:
        host = request.get_host()
    return f'{request.scheme}://{host}'


def site_link(request):
    return settings.PUBLIC_BASE_URL.rstrip('/')


def send_recovery_link(request, origin_for, heading):
    message = ''
    if request.method == 'POST':
        bound = AddressForm(request.POST)
        if bound.is_valid():
            user = User.objects.filter(
                email=bound.cleaned_data['email'],
            ).first()
            if user is not None:
                path = reverse('accounts:recover_confirm')
                link = origin_for(request).rstrip('/') + path
                send_mail(
                    'Account recovery', link, FROM_ADDRESS, [user.email],
                )
            message = NOTICE
    return show_entry(request, heading, message)


def proxy_mail(request):
    return send_recovery_link(request, public_origin, 'Recovery mail')


def fixed_mail(request):
    return send_recovery_link(request, site_link, 'Recovery mail')
