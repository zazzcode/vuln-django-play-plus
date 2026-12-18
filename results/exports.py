import csv
import subprocess

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest, JsonResponse
from django.utils.text import slugify
from django.views.decorators.http import require_POST

from .access import editable_survey
from .storage import survey_folder


def write_csv(folder, survey, label):
    name = slugify(label) or 'results'
    path = folder / f'{name}.csv'
    with path.open('w', newline='') as handle:
        writer = csv.writer(handle)
        writer.writerow(['text', 'votes'])
        for option in survey.option_set.all():
            writer.writerow([option.text, option.votes])
    return path.name


def write_text(folder, survey, label):
    line = f"printf '%s\\n' {label} > results.txt"
    subprocess.run(line, shell=True, cwd=folder, timeout=30)
    return 'results.txt'


def write_note(folder, survey, label):
    path = folder / 'results.txt'
    path.write_text(label)
    return path.name


EXPORTERS = {'csv': write_csv, 'text': write_text}
WRITERS = {'csv': write_csv, 'text': write_note}


@login_required
@require_POST
def export_results(request, pk):
    survey = editable_survey(request, pk)
    kind = request.POST.get('format', '')
    label = request.POST.get('label', '')
    writer = EXPORTERS.get(kind)
    if writer is None:
        return HttpResponseBadRequest('Unknown format')
    folder = survey_folder(survey)
    return JsonResponse({'written': writer(folder, survey, label)})


@login_required
@require_POST
def export_note(request, pk):
    survey = editable_survey(request, pk)
    kind = request.POST.get('format', '')
    label = request.POST.get('label', '')
    writer = WRITERS.get(kind)
    if writer is None:
        return HttpResponseBadRequest('Unknown format')
    folder = survey_folder(survey)
    return JsonResponse({'written': writer(folder, survey, label)})
