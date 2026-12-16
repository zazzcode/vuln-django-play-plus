from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import SavedView


@login_required
def save_view(request):
    if request.method == 'POST':
        saved = SavedView.objects.create(
            owner=request.user,
            name=request.POST.get('name', ''),
            condition=request.POST.get('condition', ''),
        )
        return redirect('reports:run_saved', view_id=saved.pk)
    return render(request, 'reports/saved_form.html')


@login_required
def run_saved_view(request, view_id):
    saved = get_object_or_404(SavedView, pk=view_id, owner=request.user)
    statement = (
        "SELECT id, title FROM workspaces_survey WHERE title = '"
        + saved.condition + "'"
    )
    from .views import fetch_all
    surveys = fetch_all(statement)
    return render(request, 'reports/saved_run.html', {'surveys': surveys})
