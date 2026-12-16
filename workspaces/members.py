from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .models import Membership, Workspace


@login_required
def add_member(request, slug):
    workspace = get_object_or_404(Workspace, slug=slug)
    if request.method == 'POST':
        chosen = request.POST.get('workspace')
        owner = Membership.objects.filter(
            user=request.user,
            workspace_id=chosen,
            role=Membership.Role.OWNER,
        ).exists()
        if not owner:
            raise PermissionDenied
        person = get_object_or_404(
            get_user_model(), username=request.POST.get('username', ''),
        )
        Membership.objects.create(
            workspace=workspace,
            user=person,
            role=Membership.Role.VOTER,
        )
        return redirect('workspaces:detail', slug=slug)
    return render(request, 'workspaces/member.html', {
        'heading': 'Add member',
        'workspace': workspace,
    })
