from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import render
from django.utils.html import escape, format_html, format_html_join
from django.utils.safestring import mark_safe

from workspaces.models import Option

from .access import editable_survey


BADGES = {
    'final': '<span class="badge final">Final</span>',
    'draft': '<span class="badge draft">Draft</span>',
}


@login_required
def chart_caption(request, pk):
    editable_survey(request, pk)
    kind = request.GET.get('kind', '')
    caption = request.GET.get('caption', '')
    match kind:
        case 'bar' | 'column' as name:
            figure = (
                f'<figure class="{name}"><figcaption>{caption}'
                '</figcaption></figure>'
            )
            return HttpResponse(figure)
        case 'pie':
            return render(request, 'results/figure.html', {
                'kind': kind, 'caption': caption,
            })
        case _:
            return HttpResponseBadRequest('Unknown figure')


@login_required
def chart_label(request, pk):
    editable_survey(request, pk)
    kind = request.GET.get('kind', '')
    caption = request.GET.get('caption', '')
    match kind:
        case 'bar' | 'column' as name:
            figure = (
                f'<figure class="{name}"><figcaption>{escape(caption)}'
                '</figcaption></figure>'
            )
            return HttpResponse(figure)
        case 'pie':
            return render(request, 'results/figure.html', {
                'kind': kind, 'caption': caption,
            })
        case _:
            return HttpResponseBadRequest('Unknown figure')


class Printout:
    def __init__(self, rows, heading):
        self.rows = rows
        self.heading = heading

    def as_table(self):
        cells = format_html_join(
            '\n', '<tr><td>{}</td><td>{}</td></tr>', self.rows,
        )
        return format_html(
            '<table><caption>{}</caption>{}</table>', self.heading, cells,
        )

    def as_banner(self):
        return mark_safe(f'<h2>{self.heading}</h2>')


class Sheet(Printout):
    def as_banner(self):
        return format_html('<h2>{}</h2>', self.heading)


def printout_rows(survey):
    return Option.objects.filter(survey=survey).values_list('text', 'votes')


@login_required
def printout(request, pk):
    survey = editable_survey(request, pk)
    style = request.GET.get('style', '')
    heading = request.GET.get('heading', '')
    block = Printout(printout_rows(survey), heading)
    method = getattr(block, 'as_' + style, None)
    if method is None:
        return HttpResponseBadRequest('Unknown style')
    return render(request, 'results/printout.html', {
        'survey': survey, 'printout': method(),
    })


@login_required
def printout_sheet(request, pk):
    survey = editable_survey(request, pk)
    style = request.GET.get('style', '')
    heading = request.GET.get('heading', '')
    block = Sheet(printout_rows(survey), heading)
    method = getattr(block, 'as_' + style, None)
    if method is None:
        return HttpResponseBadRequest('Unknown style')
    return render(request, 'results/printout.html', {
        'survey': survey, 'printout': method(),
    })


@login_required
def summary_card(request, pk):
    survey = editable_survey(request, pk)
    style = request.GET.get('style', '')
    text = request.GET.get('text', '')
    card = {'title': survey.title, 'badge': BADGES['final']}
    if style == 'custom':
        card['badge'] = text
    else:
        card['title'] = text or survey.title
    return render(request, 'results/card.html', {
        'survey': survey, 'card': card,
    })


@login_required
def summary_tile(request, pk):
    survey = editable_survey(request, pk)
    style = request.GET.get('style', '')
    text = request.GET.get('text', '')
    card = {'title': survey.title, 'badge': BADGES['final']}
    if style == 'custom':
        card['title'] = text or survey.title
    else:
        card['badge'] = BADGES.get(style, BADGES['final'])
    return render(request, 'results/card.html', {
        'survey': survey, 'card': card,
    })
