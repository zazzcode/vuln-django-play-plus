from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views import View

from .forms import DraftSurveyForm, MoveSurveyForm, TransferSurveyForm
from .models import Membership, Survey, Workspace


def member_workspace(user):
    membership = Membership.objects.filter(user=user).order_by('pk').first()
    if membership is None:
        raise PermissionDenied
    return membership.workspace


def can_edit(user, workspace):
    return Membership.objects.filter(
        user=user,
        workspace=workspace,
        role__in=(Membership.Role.OWNER, Membership.Role.EDITOR),
    ).exists()


class EditorRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        survey = get_object_or_404(Survey, pk=kwargs['pk'])
        if not can_edit(request.user, survey.workspace):
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)


@login_required
def close_survey(request, pk):
    survey = get_object_or_404(Survey, pk=pk)
    if request.method == 'POST':
        survey.closed_at = timezone.now()
        survey.save(update_fields=['closed_at'])
        return redirect('workspaces:list')
    return render(request, 'workspaces/confirm.html', {
        'heading': 'Close survey',
        'survey': survey,
    })


@method_decorator(login_required, name='dispatch')
class SurveyArchive(View, EditorRequiredMixin):
    def get(self, request, pk):
        survey = get_object_or_404(Survey, pk=pk)
        return render(request, 'workspaces/confirm.html', {
            'heading': 'Archive survey',
            'survey': survey,
        })

    def post(self, request, pk):
        survey = get_object_or_404(Survey, pk=pk)
        survey.archived_at = timezone.now()
        survey.save(update_fields=['archived_at'])
        return redirect('workspaces:list')


@method_decorator(login_required, name='dispatch')
class SurveyReopen(EditorRequiredMixin, View):
    def get(self, request, pk):
        survey = get_object_or_404(Survey, pk=pk)
        return render(request, 'workspaces/confirm.html', {
            'heading': 'Reopen survey',
            'survey': survey,
        })

    def post(self, request, pk):
        survey = get_object_or_404(Survey, pk=pk)
        survey.closed_at = None
        survey.save(update_fields=['closed_at'])
        return redirect('workspaces:list')


@login_required
def move_survey(request, pk):
    survey = get_object_or_404(Survey, pk=pk)
    if not can_edit(request.user, survey.workspace):
        raise PermissionDenied
    form = MoveSurveyForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        survey.workspace = form.cleaned_data['workspace']
        survey.save(update_fields=['workspace'])
        return redirect('workspaces:list')
    return render(request, 'workspaces/choice.html', {
        'heading': 'Move survey',
        'survey': survey,
        'form': form,
    })


@login_required
def transfer_survey(request, pk):
    survey = get_object_or_404(Survey, pk=pk)
    if not can_edit(request.user, survey.workspace):
        raise PermissionDenied
    form = TransferSurveyForm(request.user, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        survey.workspace = form.cleaned_data['workspace']
        survey.save(update_fields=['workspace'])
        return redirect('workspaces:list')
    return render(request, 'workspaces/choice.html', {
        'heading': 'Transfer survey',
        'survey': survey,
        'form': form,
    })


@login_required
def create_survey(request):
    if request.method != 'POST':
        return render(request, 'workspaces/survey_new.html', {
            'heading': 'New survey',
        })
    data = request.POST.dict()
    data.pop('csrfmiddlewaretoken', None)
    get_object_or_404(
        Workspace,
        pk=data.get('workspace_id'),
        membership__user=request.user,
    )
    data.setdefault('author_id', request.user.pk)
    Survey.objects.create(**data)
    return redirect('workspaces:list')


@login_required
def create_draft(request):
    workspace = member_workspace(request.user)
    form = DraftSurveyForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        Survey.objects.create(
            **form.cleaned_data,
            author=request.user,
            workspace=workspace,
        )
        return redirect('workspaces:list')
    return render(request, 'workspaces/survey_form.html', {
        'heading': 'Draft survey',
        'form': form,
    })
