from django.contrib.auth import authenticate, get_user_model, login
from django.shortcuts import redirect, render

from .forms import SignInForm

User = get_user_model()
ENTRY = 'accounts/entry.html'


def sign_in_page(request, heading, message):
    return render(request, ENTRY, {
        'heading': heading,
        'form': SignInForm(),
        'message': message,
    })


def kiosk_sign_in(request):
    message = ''
    if request.method == 'POST':
        form = SignInForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = User.objects.filter(username=username).first()
            if user is None:
                message = 'No account uses this name'
            elif not user.check_password(password):
                message = 'That password is wrong'
            else:
                user.backend = (
                    'django.contrib.auth.backends.ModelBackend'
                )
                login(request, user)
                return redirect('workspaces:list')
    return sign_in_page(request, 'Kiosk', message)


def desk_sign_in(request):
    message = ''
    if request.method == 'POST':
        form = SignInForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
            )
            if user is None:
                message = 'The name or password is wrong'
            else:
                login(request, user)
                return redirect('workspaces:list')
    return sign_in_page(request, 'Desk', message)
