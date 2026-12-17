import importlib

from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import HttpResponse, HttpResponseBadRequest

from polls.models import Choice


def vote_total():
    total = Choice.objects.aggregate(total=Sum('votes'))['total']
    return total or 0


def total_points(votes):
    return votes


def doubled_points(votes):
    return votes * 2


PRESETS = {
    'total': total_points,
    'double': doubled_points,
}


@login_required
def score(request):
    formula = request.GET.get('formula', '')
    votes = vote_total()
    try:
        result = eval(formula, {'votes': votes})
    except Exception:
        return HttpResponseBadRequest('Unknown score.')
    return HttpResponse(str(result), content_type='text/plain')


@login_required
def score_by_name(request):
    raw = request.GET.get('name', '')
    try:
        module, name = raw.rsplit('.', 1)
        result = getattr(importlib.import_module(module), name)()
    except Exception:
        return HttpResponseBadRequest('Unknown score.')
    return HttpResponse(str(result), content_type='text/plain')


@login_required
def score_preset(request):
    name = request.GET.get('name', '')
    preset = PRESETS.get(name)
    if preset is None:
        return HttpResponseBadRequest('Unknown score.')
    return HttpResponse(str(preset(vote_total())), content_type='text/plain')
