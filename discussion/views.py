from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from workspaces.views import get_survey


@login_required
def comments(request, survey_id):
    survey = get_survey(request.user, pk=survey_id)
    comments = survey.comment_set.filter(is_hidden=False).order_by(
        'created_at', 'pk',
    )
    return render(request, 'discussion/comments.html', {
        'survey': survey, 'comments': comments,
    })
