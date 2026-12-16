from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import SavedView
from .views import fetch_all


@login_required
def run_saved_view(request, view_id):
    saved = get_object_or_404(SavedView, pk=view_id, owner=request.user)
    statement = (
        "SELECT id, title FROM workspaces_survey WHERE title = '"
        + saved.condition + "'"
    )
    surveys = fetch_all(statement)
    return render(request, 'reports/saved_run.html', {'surveys': surveys})
