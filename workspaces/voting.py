from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import Ballot, Membership, Option, Survey


@login_required
def cast_ballot(request, pk):
    survey = get_object_or_404(Survey, pk=pk)
    if request.method == 'POST':
        voter = get_object_or_404(
            get_user_model(), pk=request.POST.get('voter'),
        )
        option = get_object_or_404(
            Option, pk=request.POST.get('option'), survey=survey,
        )
        Ballot.objects.create(
            survey=survey,
            option=option,
            voter=voter,
            cast_at=timezone.now(),
        )
        return redirect('workspaces:list')
    return render(request, 'workspaces/vote.html', {
        'heading': 'Vote',
        'survey': survey,
    })


@login_required
def moderate(request, pk):
    survey = get_object_or_404(Survey, pk=pk)
    role = request.COOKIES.get('workspace_role', '')
    if role not in (Membership.Role.OWNER, Membership.Role.EDITOR):
        raise PermissionDenied
    if request.method == 'POST':
        survey.details = request.POST.get('note', '')
        survey.save(update_fields=['details'])
        return redirect('workspaces:list')
    return render(request, 'workspaces/note.html', {
        'heading': 'Moderate',
        'survey': survey,
    })


@login_required
def respond(request, pk):
    survey = get_object_or_404(Survey, pk=pk)
    if request.method == 'POST':
        option = get_object_or_404(
            Option, pk=request.POST.get('option'), survey=survey,
        )
        Ballot.objects.create(
            survey=survey,
            option=option,
            voter=request.user,
            cast_at=timezone.now(),
        )
        return redirect('workspaces:list')
    return render(request, 'workspaces/vote.html', {
        'heading': 'Respond',
        'survey': survey,
    })
