from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import connection
from django.db.models.expressions import RawSQL
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.views import View
from psycopg import sql

from workspaces.models import Option, Survey

from .activity import build_activity_sql
from .columns import select_columns
from .history import TEXT_MATCH, build_history_sql
from .json_filters import theme_clause
from .maintenance import clear_options, reset_options
from .measures import option_measure
from .models import SavedView, SurveyReport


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


RANK_COLUMNS = {
    'votes': 'votes',
    'text': 'text',
    'position': 'position',
}
RANK_DIRECTIONS = {
    'asc': 'ASC',
    'desc': 'DESC',
}
LISTED_TABLES = {
    'options': 'workspaces_option',
    'surveys': 'workspaces_survey',
}


def composed_sql(statement):
    connection.ensure_connection()
    return statement.as_string(connection.connection)


@login_required
def ranking(request):
    sort = request.GET.get('sort', 'votes')
    direction = request.GET.get('dir', '')
    statement = (
        'SELECT id, text, votes, position FROM workspaces_option '
        f'ORDER BY {sort} {direction}'
    )
    options = fetch_all(statement)
    return render(request, 'reports/ranking.html', {'options': options})


@login_required
def ranking_board(request):
    sort = RANK_COLUMNS.get(request.GET.get('sort', ''), 'votes')
    direction = RANK_DIRECTIONS.get(request.GET.get('dir', ''), 'DESC')
    statement = (
        'SELECT id, text, votes, position FROM workspaces_option '
        f'ORDER BY {sort} {direction}'
    )
    options = fetch_all(statement)
    return render(request, 'reports/ranking.html', {'options': options})


@login_required
def table_rows(request):
    name = request.GET.get('name', '')
    statement = sql.SQL('SELECT * FROM {}').format(sql.SQL(name))
    rows = fetch_all(composed_sql(statement))
    return render(request, 'reports/tables.html', {'rows': rows})


@login_required
def column_listing(request):
    fields = request.GET.get('fields', 'text')
    rows = fetch_all(select_columns(fields))
    return render(request, 'reports/columns.html', {'rows': rows})


@login_required
def table_view(request):
    table = LISTED_TABLES.get(request.GET.get('name', ''))
    if table is None:
        raise Http404
    statement = sql.SQL('SELECT * FROM {}').format(sql.Identifier(table))
    rows = fetch_all(composed_sql(statement))
    return render(request, 'reports/tables.html', {'rows': rows})


@login_required
def settings_by_key(request):
    key = request.GET.get('key', '')
    statement = (
        'SELECT id, title, '
        f"settings->>'{key}' AS setting "
        'FROM workspaces_survey'
    )
    rows = fetch_all(statement)
    return render(request, 'reports/settings.html', {'rows': rows})


@login_required
def settings_theme(request):
    theme = request.GET.get('theme', '')
    statement = (
        'SELECT id, title FROM workspaces_survey WHERE '
        + theme_clause(theme)
    )
    surveys = fetch_all(statement)
    return render(
        request, 'reports/settings_theme.html', {'surveys': surveys},
    )


@login_required
def settings_value(request):
    key = request.GET.get('key', '')
    statement = (
        'SELECT id, title, '
        'settings->>%s AS setting '
        'FROM workspaces_survey'
    )
    rows = fetch_all(statement, [key])
    return render(request, 'reports/settings.html', {'rows': rows})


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
def adjust_votes(request):
    if request.method == 'POST':
        amount = request.POST.get('amount', '0')
        option = request.POST.get('option', '0')
        statement = (
            'UPDATE workspaces_option '
            f'SET votes = votes + {amount} WHERE id = {option}'
        )
        with connection.cursor() as cursor:
            cursor.execute(statement)
    options = Option.objects.all()
    return render(request, 'reports/adjust.html', {'options': options})


@login_required
def clear_option_rows(request):
    if request.method == 'POST':
        clear_options(request.POST.getlist('ids'))
    options = Option.objects.all()
    return render(request, 'reports/option_rows.html', {'options': options})


@login_required
def reset_option_rows(request):
    failed = False
    if request.method == 'POST':
        failed = reset_options(request.POST.getlist('ids')) is None
    options = Option.objects.all()
    if failed:
        return HttpResponseBadRequest('Choose a listed option.')
    return render(request, 'reports/option_rows.html', {'options': options})
