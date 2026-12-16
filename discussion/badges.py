from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.utils.html import format_html, format_html_join

from workspaces.views import visible_surveys


def label_badge(label, count):
    return format_html('<b>' + label + '</b> {}', count)


def badge_row(label, rows):
    return format_html_join('', f'<i>{label}</i>{{}}', rows)


def tag_badge(label, count):
    return format_html('<b>{}</b> {}', label, count)


def comment_totals(user):
    surveys = visible_surveys(user).order_by('pk')
    return [
        (survey.comment_set.filter(is_hidden=False).count(),)
        for survey in surveys
    ]


@login_required
def badge(request):
    label = request.GET.get('label', '')
    totals = comment_totals(request.user)
    count = sum(row[0] for row in totals)
    return HttpResponse(label_badge(label, count))


@login_required
def badges(request):
    label = request.GET.get('label', '')
    rows = comment_totals(request.user) or [(0,)]
    return HttpResponse(badge_row(label, rows))


@login_required
def tag(request):
    label = request.GET.get('label', '')
    totals = comment_totals(request.user)
    count = sum(row[0] for row in totals)
    return HttpResponse(tag_badge(label, count))
