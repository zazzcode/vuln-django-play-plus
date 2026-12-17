import shlex
import subprocess

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse


def run_grep(command):
    completed = subprocess.run(
        command,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=30,
    )
    text = completed.stdout + completed.stderr
    return HttpResponse(text, content_type='text/plain')


@login_required
def search_files(request):
    term = request.GET.get('term', '')
    directory = settings.REPORT_DIR
    return run_grep(['grep', '-r', term, directory])


@login_required
def search_with_options(request):
    options = request.GET.get('options', '')
    directory = settings.REPORT_DIR
    return run_grep(['grep', *shlex.split(options), directory])


@login_required
def search_plain(request):
    term = request.GET.get('term', '')
    directory = settings.REPORT_DIR
    return run_grep(['grep', '-rF', '-e', term, '--', directory])
