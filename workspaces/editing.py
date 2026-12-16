from django.shortcuts import get_object_or_404, redirect, render

from .decorators import any_owner, owner_of
from .models import Workspace


@any_owner
def rename_workspace(request, slug):
    workspace = get_object_or_404(Workspace, slug=slug)
    if request.method == 'POST':
        workspace.name = request.POST.get('name', '')
        workspace.save(update_fields=['name'])
        return redirect('workspaces:detail', slug=slug)
    return render(request, 'workspaces/rename.html', {
        'heading': 'Rename',
        'workspace': workspace,
    })


@owner_of
def describe_workspace(request, membership):
    workspace = membership.workspace
    if request.method == 'POST':
        workspace.description = request.POST.get('description', '')
        workspace.save(update_fields=['description'])
        return redirect('workspaces:detail', slug=workspace.slug)
    return render(request, 'workspaces/describe.html', {
        'heading': 'Description',
        'workspace': workspace,
    })
