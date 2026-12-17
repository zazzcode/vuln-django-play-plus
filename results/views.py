from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from workspaces.models import Ballot

from .access import editable_survey


@login_required
def summary(request, pk):
    survey = editable_survey(request, pk)
    return render(request, 'results/summary.html', {
        'survey': survey,
        'options': survey.option_set.all(),
        'ballots': Ballot.objects.filter(survey=survey).count(),
    })
