from pathlib import Path

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, Http404

from .access import editable_survey
from .storage import layouts_folder, survey_folder


SHEETS = {'summary': 'summary.csv', 'votes': 'votes.csv'}
PARTS = ('summary', 'votes')
LAYOUTS = {'wide': 'layout-wide.txt', 'narrow': 'layout-narrow.txt'}


@login_required
def download_sheet(request, pk):
    survey = editable_survey(request, pk)
    kind = request.GET.get('type', '')
    name = request.GET.get('name', '')
    folder = survey_folder(survey)
    match kind:
        case 'summary' | 'votes':
            path = folder / SHEETS[kind]
        case _:
            path = folder / name
    if not path.is_file():
        raise Http404('No such sheet')
    return FileResponse(path.open('rb'), filename=path.name)


@login_required
def download_file(request, pk):
    survey = editable_survey(request, pk)
    kind = request.GET.get('type', '')
    name = request.GET.get('name', '')
    folder = survey_folder(survey)
    match kind:
        case 'summary' | 'votes':
            path = folder / SHEETS[kind]
        case _:
            path = folder / Path(name).name
    if not path.is_file():
        raise Http404('No such sheet')
    return FileResponse(path.open('rb'), filename=path.name)


@login_required
def part_file(request, pk):
    survey = editable_survey(request, pk)
    part = request.GET.get('part', '')
    folder = survey_folder(survey)
    if part in PARTS:
        pass
    else:
        messages.warning(request, 'This part is not in the usual list.')
    path = folder / f'{part}.csv'
    if not path.is_file():
        raise Http404('No such file')
    return FileResponse(path.open('rb'), filename=path.name)


@login_required
def part_download(request, pk):
    survey = editable_survey(request, pk)
    part = request.GET.get('part', '')
    folder = survey_folder(survey)
    if part in PARTS:
        pass
    else:
        raise Http404('No such part')
    path = folder / f'{part}.csv'
    if not path.is_file():
        raise Http404('No such file')
    return FileResponse(path.open('rb'), filename=path.name)


@login_required
def layout_file(request, pk):
    editable_survey(request, pk)
    kind = request.GET.get('kind', '')
    name = LAYOUTS.get(kind, kind)
    path = layouts_folder() / name
    if not path.is_file():
        raise Http404('No such layout')
    return FileResponse(path.open('rb'), filename=path.name)


@login_required
def layout_preset(request, pk):
    editable_survey(request, pk)
    kind = request.GET.get('kind', '')
    name = LAYOUTS.get(kind, LAYOUTS['wide'])
    path = layouts_folder() / name
    if not path.is_file():
        raise Http404('No such layout')
    return FileResponse(path.open('rb'), filename=path.name)
