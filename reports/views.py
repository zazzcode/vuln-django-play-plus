from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import connection
from django.db.models.expressions import RawSQL
from django.http import HttpResponseBadRequest
from django.shortcuts import render
from django.views import View

from workspaces.models import Survey

from .activity import build_activity_sql
from .history import TEXT_MATCH, build_history_sql
from .measures import option_measure
from .models import SurveyReport


SURVEY_SELECT = (
    'SELECT id, title, is_draft, author_id FROM workspaces_survey'
)


def fetch_all(sql, params=None):
    with connection.cursor() as cursor:
        if params is None:
            cursor.execute(sql)
        else:
            cursor.execute(sql, params)
        columns = [column[0] for column in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


@login_required
def ballot_search(request):
    note = request.GET.get('note', '')
    sql = (
        'SELECT id, survey_id, option_id, voter_id, note, cast_at '
        'FROM workspaces_ballot '
        f"WHERE note {TEXT_MATCH} '%{note}'"
    )
    ballots = fetch_all(sql)
    return render(request, 'reports/ballots.html', {'ballots': ballots})


class ActivityView(LoginRequiredMixin, View):
    def get(self, request):
        sql = build_activity_sql(request.GET)
        ballots = fetch_all(sql)
        return render(request, 'reports/activity.html', {'ballots': ballots})


class HistoryView(LoginRequiredMixin, View):
    def get(self, request):
        sql, params = build_history_sql(request.GET)
        ballots = fetch_all(sql, params)
        return render(request, 'reports/history.html', {'ballots': ballots})


@login_required
def survey_titles(request):
    title = request.GET.get('title', '')
    sql = (
        SURVEY_SELECT + ' WHERE is_draft = false AND title ' + TEXT_MATCH
        + " '%%%%%s%%%%'"
    )
    surveys = Survey.objects.raw(sql % title)
    return render(request, 'reports/surveys.html', {'surveys': surveys})


@login_required
def surveys_by_author(request):
    author = request.GET.get('author', '')
    surveys = SurveyReport.objects.written_by(author)
    return render(request, 'reports/surveys.html', {'surveys': surveys})


@login_required
def survey_lookup(request):
    title = request.GET.get('title', '')
    sql = SURVEY_SELECT + ' WHERE is_draft = false AND title '
    sql += TEXT_MATCH + ' %s'
    surveys = Survey.objects.raw(sql, [f'%{title}%'])
    return render(request, 'reports/surveys.html', {'surveys': surveys})


@login_required
def open_surveys(request):
    word = request.GET.get('word', '')
    surveys = Survey.objects.filter(is_draft=False).extra(
        where=["title " + TEXT_MATCH + " '%%" + word + "%%'"],
    )
    return render(request, 'reports/open.html', {'surveys': surveys})


@login_required
def weighted_surveys(request):
    weight = request.GET.get('weight', '1')
    surveys = SurveyReport.objects.filter(is_draft=False).weighted(weight)
    return render(request, 'reports/weighted.html', {'surveys': surveys})


@login_required
def open_survey_search(request):
    word = request.GET.get('word', '')
    surveys = Survey.objects.filter(is_draft=False).extra(
        where=["title " + TEXT_MATCH + " %s"], params=[f'%{word}%'],
    )
    return render(request, 'reports/open.html', {'surveys': surveys})


@login_required
def popular_surveys(request):
    minimum = request.GET.get('minimum', '0')
    surveys = Survey.objects.filter(is_draft=False).annotate(
        total=RawSQL(
            '(SELECT count(*) FROM workspaces_option WHERE '
            'workspaces_option.survey_id = workspaces_survey.id AND '
            f'votes > {minimum})', [],
        ),
    ).order_by('-total')
    return render(request, 'reports/popular.html', {'surveys': surveys})


@login_required
def measured_options(request):
    measure = request.GET.get('measure', 'abs')
    options = option_measure(measure)
    return render(request, 'reports/options.html', {'options': options})


@login_required
def popular_in_range(request):
    minimum = request.GET.get('minimum', '0')
    try:
        floor = int(minimum)
    except ValueError:
        return HttpResponseBadRequest('Minimum must be a whole number.')
    surveys = Survey.objects.filter(is_draft=False).annotate(
        total=RawSQL(
            '(SELECT count(*) FROM workspaces_option WHERE '
            'workspaces_option.survey_id = workspaces_survey.id AND '
            'votes > %s)', [floor],
        ),
    ).order_by('-total')
    return render(request, 'reports/popular.html', {'surveys': surveys})
