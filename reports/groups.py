from django.db.models import FilteredRelation, Q
from django.http import HttpResponseBadRequest
from django.shortcuts import render

from workspaces.models import Survey


PRESET_GROUPS = {
    'popular': 10,
    'active': 5,
    'starting': 1,
}


def option_groups(request):
    surveys = Survey.objects.filter(is_draft=False)
    relations = {
        name: FilteredRelation(
            'option',
            condition=Q(option__votes__gte=int(value)),
        )
        for name, value in request.GET.items()
    }
    surveys = surveys.annotate(**relations)
    for name in relations:
        surveys = surveys.filter(**{f'{name}__isnull': False})
    return render(
        request, 'reports/groups.html', {'surveys': surveys.distinct()},
    )


def preset_groups(request):
    choice = request.GET.get('show', '')
    if choice not in PRESET_GROUPS:
        return HttpResponseBadRequest('Unknown group preset.')
    threshold = PRESET_GROUPS[choice]
    relations = {
        choice: FilteredRelation(
            'option',
            condition=Q(option__votes__gte=threshold),
        ),
    }
    surveys = Survey.objects.filter(is_draft=False).annotate(**relations)
    surveys = surveys.filter(**{f'{choice}__isnull': False}).distinct()
    return render(request, 'reports/groups.html', {'surveys': surveys})
