import json

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View
from django.views.decorators.http import require_POST

from .access import editable_survey


@login_required
def continue_to(request, pk):
    survey = editable_survey(request, pk)
    step = request.GET.get('step', '')
    next_url = request.GET.get('next', '')
    match step:
        case 'back' if next_url:
            return redirect(next_url)
        case 'back':
            return redirect('results:summary', pk=survey.pk)
        case _:
            return redirect('results:summary', pk=survey.pk)


@method_decorator(login_required, name='dispatch')
class ShareView(View):
    def get(self, request, pk):
        survey = editable_survey(request, pk)
        return render(request, 'results/share.html', {
            'survey': survey, 'next': request.GET.get('next', ''),
        })

    def post(self, request, pk):
        survey = editable_survey(request, pk)
        target = request.POST.get('next', '')
        if target:
            return redirect(target)
        return redirect('results:summary', pk=survey.pk)


@method_decorator(login_required, name='dispatch')
class ShareFormView(View):
    def get(self, request, pk):
        survey = editable_survey(request, pk)
        return render(request, 'results/share.html', {
            'survey': survey, 'next': request.GET.get('next', ''),
        })

    def post(self, request, pk):
        survey = editable_survey(request, pk)
        target = request.POST.get('next', '')
        if url_has_allowed_host_and_scheme(
            target,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(target)
        return redirect('results:summary', pk=survey.pk)


@login_required
def proceed_to(request, pk):
    survey = editable_survey(request, pk)
    step = request.GET.get('step', '')
    next_url = request.GET.get('next', '')
    match step:
        case 'back' if url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(next_url)
        case 'back':
            return redirect('results:summary', pk=survey.pk)
        case _:
            return redirect('results:summary', pk=survey.pk)


def review_then(request):
    try:
        return json.loads(request.body or b'{}')['then']
    except (json.JSONDecodeError, KeyError, TypeError):
        return None


@login_required
@require_POST
def finish_review(request, pk):
    survey = editable_survey(request, pk)
    then = review_then(request)
    summary = reverse('results:summary', args=[survey.pk])
    survey.settings['reviewed'] = True
    survey.save(update_fields=['settings'])
    if then == 'next':
        target = request.GET.get('next') or summary
    else:
        target = summary
    return redirect(target)


@login_required
@require_POST
def complete_review(request, pk):
    survey = editable_survey(request, pk)
    then = review_then(request)
    summary = reverse('results:summary', args=[survey.pk])
    survey.settings['reviewed'] = True
    survey.save(update_fields=['settings'])
    target = summary
    if then == 'next':
        address = request.GET.get('next', '')
        if url_has_allowed_host_and_scheme(
            address,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            target = address
    return redirect(target)
