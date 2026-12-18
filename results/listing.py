import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import connection
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from workspaces.models import Option

from .access import editable_survey


def fetch_options(statement):
    with connection.cursor() as cursor:
        cursor.execute(statement)
        return cursor.fetchall()


def option_rows(rows):
    return [{'text': row[0], 'votes': row[1]} for row in rows]


@login_required
def option_list(request, pk):
    survey = editable_survey(request, pk)
    mode = request.GET.get('mode', 'text')
    term = request.GET.get('term', '')
    match mode:
        case 'text':
            statement = (
                'SELECT text, votes FROM workspaces_option '
                f"WHERE survey_id = {survey.pk} AND text LIKE '%{term}%'"
            )
            rows = fetch_options(statement)
        case 'votes':
            try:
                least = int(term)
            except ValueError:
                return HttpResponseBadRequest('Unknown term')
            rows = Option.objects.filter(
                survey=survey, votes__gte=least,
            ).values_list('text', 'votes')
        case _:
            rows = []
    return render(request, 'results/options.html', {
        'survey': survey, 'rows': option_rows(rows),
    })


@login_required
def option_table(request, pk):
    survey = editable_survey(request, pk)
    mode = request.GET.get('mode', 'text')
    term = request.GET.get('term', '')
    match mode:
        case 'text':
            rows = Option.objects.filter(
                survey=survey, text__icontains=term,
            ).values_list('text', 'votes')
        case 'votes':
            try:
                least = int(term)
            except ValueError:
                return HttpResponseBadRequest('Unknown term')
            statement = (
                'SELECT text, votes FROM workspaces_option '
                f'WHERE survey_id = {survey.pk} AND votes >= {least}'
            )
            rows = fetch_options(statement)
        case _:
            rows = []
    return render(request, 'results/options.html', {
        'survey': survey, 'rows': option_rows(rows),
    })


@login_required
def option_search(request, pk):
    survey = editable_survey(request, pk)
    mode = request.GET.get('mode', 'text')
    term = request.GET.get('term', '')
    if mode == 'text':
        statement = (
            'SELECT text, votes FROM workspaces_option '
            f"WHERE survey_id = {survey.pk} AND text LIKE '%{term}%'"
        )
        rows = fetch_options(statement)
    elif mode == 'votes':
        try:
            least = int(term)
        except ValueError:
            return HttpResponseBadRequest('Unknown term')
        rows = Option.objects.filter(
            survey=survey, votes__gte=least,
        ).values_list('text', 'votes')
    else:
        rows = []
    return render(request, 'results/options.html', {
        'survey': survey, 'rows': option_rows(rows),
    })


@login_required
def option_finder(request, pk):
    survey = editable_survey(request, pk)
    mode = request.GET.get('mode', 'text')
    term = request.GET.get('term', '')
    if mode == 'text':
        rows = Option.objects.filter(
            survey=survey, text__icontains=term,
        ).values_list('text', 'votes')
    elif mode == 'votes':
        try:
            least = int(term)
        except ValueError:
            return HttpResponseBadRequest('Unknown term')
        statement = (
            'SELECT text, votes FROM workspaces_option '
            f'WHERE survey_id = {survey.pk} AND votes >= {least}'
        )
        rows = fetch_options(statement)
    else:
        rows = []
    return render(request, 'results/options.html', {
        'survey': survey, 'rows': option_rows(rows),
    })


@login_required
def column_values(request, pk):
    survey = editable_survey(request, pk)
    column = request.GET.get('column', '')
    match column:
        case 'votes' | 'position':
            pass
        case _:
            messages.info(
                request, 'Showing a column outside the usual list.',
            )
    with connection.cursor() as cursor:
        cursor.execute(
            f'SELECT text, {column} FROM workspaces_option '
            'WHERE survey_id = %s',
            [survey.pk],
        )
        rows = cursor.fetchall()
    return render(request, 'results/column.html', {
        'survey': survey, 'column': column, 'rows': rows,
    })


@login_required
def column_report(request, pk):
    survey = editable_survey(request, pk)
    column = request.GET.get('column', '')
    match column:
        case 'votes' | 'position':
            pass
        case _:
            return HttpResponseBadRequest('Unknown column')
    with connection.cursor() as cursor:
        cursor.execute(
            f'SELECT text, {column} FROM workspaces_option '
            'WHERE survey_id = %s',
            [survey.pk],
        )
        rows = cursor.fetchall()
    return render(request, 'results/column.html', {
        'survey': survey, 'column': column, 'rows': rows,
    })


def lookup_body(request):
    try:
        return json.loads(request.body or b'{}')['value']
    except (json.JSONDecodeError, KeyError, TypeError):
        return None


def lookup_rows_for(survey, clause, params):
    with connection.cursor() as cursor:
        cursor.execute(
            'SELECT text, votes FROM workspaces_option '
            f'WHERE survey_id = %s AND {clause}',
            [survey.pk, *params],
        )
        return cursor.fetchall()


@login_required
@require_POST
def lookup_options(request, pk):
    survey = editable_survey(request, pk)
    field = request.GET.get('field', '')
    value = lookup_body(request)
    if field == 'votes':
        try:
            least = int(value)
        except (TypeError, ValueError):
            return HttpResponseBadRequest('Unknown value')
        clause, params = 'votes >= %s', [least]
    else:
        clause, params = f"text = '{value}'", []
    rows = lookup_rows_for(survey, clause, params)
    return JsonResponse({'rows': [
        {'text': text, 'votes': votes} for text, votes in rows
    ]})


@login_required
@require_POST
def lookup_rows(request, pk):
    survey = editable_survey(request, pk)
    field = request.GET.get('field', '')
    value = lookup_body(request)
    if field == 'votes':
        try:
            least = int(value)
        except (TypeError, ValueError):
            return HttpResponseBadRequest('Unknown value')
        clause, params = 'votes >= %s', [least]
    else:
        clause, params = 'text = %s', [str(value)]
    rows = lookup_rows_for(survey, clause, params)
    return JsonResponse({'rows': [
        {'text': text, 'votes': votes} for text, votes in rows
    ]})
