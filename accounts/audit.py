import logging
from pathlib import Path

from django.conf import settings
from django.contrib.auth import authenticate, get_user_model, login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import FeedbackForm, RecordForm

logger = logging.getLogger(__name__)
User = get_user_model()
ENTRY = 'accounts/entry.html'
PEOPLE = 'accounts/people.html'


def open_account(request, username, password):
    user = authenticate(request, username=username, password=password)
    if user is None:
        return None
    login(request, user)
    return user


def audited_sign_in(request):
    message = ''
    form = RecordForm()
    if request.method == 'POST':
        logger.info('sign-in %s', request.POST.dict())
        form = RecordForm(request.POST)
        if form.is_valid():
            user = open_account(
                request,
                form.cleaned_data['username'],
                form.cleaned_data['password'],
            )
            if user is None:
                message = 'The name or password is wrong'
            else:
                return redirect('workspaces:list')
    return render(request, ENTRY, {
        'heading': 'Recorded sign-in',
        'form': form,
        'message': message,
    })


def noted_sign_in(request):
    message = ''
    form = RecordForm()
    if request.method == 'POST':
        posted = {
            key: value
            for key, value in request.POST.items()
            if key not in (
                'password', 'code', 'token', 'authorization',
            )
        }
        logger.info('sign-in %s', posted)
        form = RecordForm(request.POST)
        if form.is_valid():
            user = open_account(
                request,
                form.cleaned_data['username'],
                form.cleaned_data['password'],
            )
            if user is None:
                message = 'The name or password is wrong'
            else:
                return redirect('workspaces:list')
    return render(request, ENTRY, {
        'heading': 'Noted sign-in',
        'form': form,
        'message': message,
    })


def trace_page(request, rest=''):
    return render(request, PEOPLE, {
        'heading': 'Trace',
        'q': rest,
        'people': [],
        'note': '',
    })


def people_named(q):
    if not q:
        return User.objects.none()
    return User.objects.filter(username__icontains=q)


def people_page(request, heading, q):
    return render(request, PEOPLE, {
        'heading': heading,
        'q': q,
        'people': people_named(q),
        'note': '',
    })


@login_required
def logged_search(request):
    q = request.GET.get('q', '')
    logger.info(f'search {q}')
    return people_page(request, 'Search', q)


@login_required
def logged_find(request):
    q = request.GET.get('q', '')
    logger.info('find %r', q)
    return people_page(request, 'Find', q)


@login_required
def append_feedback(request):
    message = ''
    form = FeedbackForm()
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            text = form.cleaned_data['text']
            path = Path(settings.FEEDBACK_LOG)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('a', encoding='utf-8') as handle:
                handle.write(f'{user};{text}\n')
            message = 'Saved'
    return render(request, ENTRY, {
        'heading': 'Feedback',
        'form': form,
        'message': message,
    })
