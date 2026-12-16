from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .models import Bookmark


BOOKMARK_FIELDS = {
    'title': 'title',
    'details': 'details',
}


@login_required
def save_bookmark(request):
    if request.method == 'POST':
        bookmark = Bookmark.objects.create(
            owner=request.user,
            name=request.POST.get('name', ''),
            field=request.POST.get('field', ''),
            value=request.POST.get('value', ''),
        )
        return redirect('reports:run_bookmark', bookmark_id=bookmark.pk)
    return render(request, 'reports/bookmark_form.html')


@login_required
def run_bookmark(request, bookmark_id):
    bookmark = get_object_or_404(
        Bookmark, pk=bookmark_id, owner=request.user,
    )
    column = BOOKMARK_FIELDS.get(bookmark.field)
    if column is None:
        raise Http404
    statement = (
        'SELECT id, title FROM workspaces_survey WHERE '
        f'{column} = %s'
    )
    from .views import fetch_all
    surveys = fetch_all(statement, [bookmark.value])
    return render(
        request, 'reports/bookmark_run.html', {'surveys': surveys},
    )
