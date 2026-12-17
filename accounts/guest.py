from django.contrib.auth import authenticate
from django.contrib.sessions.backends.db import SessionStore
from django.shortcuts import render

from .forms import SignInForm

ENTRY = 'accounts/entry.html'
PEOPLE = 'accounts/people.html'


def named_member(request, username, password):
    user = authenticate(request, username=username, password=password)
    if user is None:
        return ''
    return user.get_username()


def guest_sign_in(request):
    message = ''
    form = SignInForm()
    if request.method == 'POST':
        form = SignInForm(request.POST)
        if form.is_valid():
            member = named_member(
                request,
                form.cleaned_data['username'],
                form.cleaned_data['password'],
            )
            if member:
                request.session['member'] = member
                message = 'Welcome'
            else:
                message = 'The name or password is wrong'
    return render(request, ENTRY, {
        'heading': 'Guest',
        'form': form,
        'message': message,
    })


def visitor_sign_in(request):
    message = ''
    form = SignInForm()
    if request.method == 'POST':
        form = SignInForm(request.POST)
        if form.is_valid():
            member = named_member(
                request,
                form.cleaned_data['username'],
                form.cleaned_data['password'],
            )
            if member:
                request.session.cycle_key()
                request.session['member'] = member
                message = 'Welcome'
            else:
                message = 'The name or password is wrong'
    return render(request, ENTRY, {
        'heading': 'Visitor',
        'form': form,
        'message': message,
    })


def continue_session(request):
    member = ''
    if 's' in request.GET:
        store = SessionStore(session_key=request.GET['s'])
        store.modified = True
        member = store.get('member', '')
        request.session = store
    return render(request, PEOPLE, {
        'heading': 'Continue',
        'q': '',
        'people': [],
        'note': member,
    })
