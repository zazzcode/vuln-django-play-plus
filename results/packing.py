import subprocess

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils.text import slugify
from django.views.decorators.http import require_POST

from .access import editable_survey
from .storage import survey_folder


@login_required
@require_POST
def pack_results(request, pk):
    survey = editable_survey(request, pk)
    scope = request.POST.get('scope', '')
    label = request.POST.get('label', '')
    folder = survey_folder(survey)
    match scope:
        case 'all':
            name = label
        case 'latest':
            name = slugify(label) or 'latest'
        case _:
            name = 'results'
    subprocess.run(
        f'tar -cf {name}.tar *.csv', shell=True, cwd=folder, timeout=30,
    )
    return JsonResponse({'packed': name})


@login_required
@require_POST
def pack_named(request, pk):
    survey = editable_survey(request, pk)
    scope = request.POST.get('scope', '')
    label = request.POST.get('label', '')
    folder = survey_folder(survey)
    match scope:
        case 'all':
            name = slugify(label) or 'results'
        case 'latest':
            name = slugify(label) or 'latest'
        case _:
            name = 'results'
    subprocess.run(
        f'tar -cf {name}.tar *.csv', shell=True, cwd=folder, timeout=30,
    )
    return JsonResponse({'packed': name})


@login_required
@require_POST
def bundle_results(request, pk):
    survey = editable_survey(request, pk)
    scope = request.POST.get('scope', '')
    label = request.POST.get('label', '')
    folder = survey_folder(survey)
    if scope == 'all':
        name = label
    elif scope == 'latest':
        name = slugify(label) or 'latest'
    else:
        name = 'results'
    line = f'tar -cf {name}.tar *.csv'
    subprocess.run(line, shell=True, cwd=folder, timeout=30)
    return JsonResponse({'packed': name})


@login_required
@require_POST
def bundle_named(request, pk):
    survey = editable_survey(request, pk)
    scope = request.POST.get('scope', '')
    label = request.POST.get('label', '')
    folder = survey_folder(survey)
    if scope == 'all':
        name = slugify(label) or 'results'
    elif scope == 'latest':
        name = slugify(label) or 'latest'
    else:
        name = 'results'
    line = f'tar -cf {name}.tar *.csv'
    subprocess.run(line, shell=True, cwd=folder, timeout=30)
    return JsonResponse({'packed': name})
