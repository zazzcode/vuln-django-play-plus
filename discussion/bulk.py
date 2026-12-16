from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import Comment


@login_required
def clear_comments(request):
    if request.method == 'POST':
        for pk in request.POST.getlist('ids'):
            Comment.objects.get(pk=pk).delete()
        return redirect('workspaces:list')
    return render(request, 'discussion/comment_ids.html')


@login_required
def tidy_comments(request):
    if request.method == 'POST':
        owned = Comment.objects.filter(author=request.user)
        for pk in request.POST.getlist('ids'):
            get_object_or_404(owned, pk=pk).delete()
        return redirect('workspaces:list')
    return render(request, 'discussion/comment_ids.html')
