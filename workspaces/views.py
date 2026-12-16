from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import Membership, Survey


def visible_surveys(user):
    member = Q(workspace__membership__user=user)
    elevated = Q(workspace__membership__role__in=(
        Membership.Role.OWNER, Membership.Role.EDITOR,
    ))
    return Survey.objects.filter(member & (Q(is_draft=False) | elevated))


@login_required
def workspace_list(request):
    memberships = Membership.objects.filter(user=request.user).select_related(
        'workspace',
    ).order_by('workspace__name', 'workspace__slug')
    return render(request, 'workspaces/list.html', {
        'memberships': memberships,
    })


@login_required
def workspace_detail(request, slug):
    membership = get_object_or_404(
        Membership.objects.select_related('workspace'),
        user=request.user, workspace__slug=slug,
    )
    surveys = visible_surveys(request.user).filter(
        workspace=membership.workspace,
    ).order_by('title', 'pk')
    return render(request, 'workspaces/detail.html', {
        'workspace': membership.workspace, 'surveys': surveys,
    })


def get_survey(user, **lookup):
    return get_object_or_404(
        visible_surveys(user).select_related('workspace'), **lookup,
    )


@login_required
def survey_detail(request, slug, pk):
    survey = get_survey(request.user, workspace__slug=slug, pk=pk)
    return render(request, 'workspaces/survey.html', {'survey': survey})


@login_required
def survey_results(request, slug, pk):
    survey = get_survey(request.user, workspace__slug=slug, pk=pk)
    return render(request, 'workspaces/results.html', {
        'survey': survey, 'options': survey.option_set.all(),
    })
