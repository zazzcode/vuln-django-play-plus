from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import render
from django.utils.html import escape

from .access import editable_survey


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
