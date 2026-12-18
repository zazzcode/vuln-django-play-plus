from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from workspaces.models import Ballot

from .access import editable_survey


@login_required
def ballot_list(request, pk):
    survey = editable_survey(request, pk)
    order = request.GET.get('order', 'recent')
    match order:
        case 'recent':
            order = '-cast_at'
        case 'voter':
            order = 'voter__username'
    ballots = Ballot.objects.filter(survey=survey).order_by(order)
    return render(request, 'results/ballots.html', {
        'survey': survey, 'ballots': ballots,
    })


@login_required
def ballot_table(request, pk):
    survey = editable_survey(request, pk)
    order = request.GET.get('order', 'recent')
    field = 'cast_at'
    match order:
        case 'recent':
            field = '-cast_at'
        case 'voter':
            field = 'voter__username'
    ballots = Ballot.objects.filter(survey=survey).order_by(field)
    return render(request, 'results/ballots.html', {
        'survey': survey, 'ballots': ballots,
    })


@login_required
def ballot_rows(request, pk):
    survey = editable_survey(request, pk)
    order = request.GET.get('order', 'recent')
    if order == 'recent':
        order = '-cast_at'
    elif order == 'voter':
        order = 'voter__username'
    ballots = Ballot.objects.filter(survey=survey).order_by(order)
    return render(request, 'results/ballots.html', {
        'survey': survey, 'ballots': ballots,
    })


@login_required
def ballot_grid(request, pk):
    survey = editable_survey(request, pk)
    order = request.GET.get('order', 'recent')
    field = 'cast_at'
    if order == 'recent':
        field = '-cast_at'
    elif order == 'voter':
        field = 'voter__username'
    ballots = Ballot.objects.filter(survey=survey).order_by(field)
    return render(request, 'results/ballots.html', {
        'survey': survey, 'ballots': ballots,
    })
