import logging
import traceback
import uuid

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse

from workspaces.models import Survey

logger = logging.getLogger(__name__)


def load_survey(request):
    return Survey.objects.get(pk=request.GET.get('id'))


@login_required
def report(request):
    try:
        survey = load_survey(request)
    except Exception:
        return HttpResponse(traceback.format_exc())
    return JsonResponse({'title': survey.title})


@login_required
def summary(request):
    try:
        survey = load_survey(request)
    except Exception:
        logger.exception('survey summary')
        reference = uuid.uuid4().hex[:8]
        return HttpResponse(f'Reference {reference}', status=400)
    return JsonResponse({'title': survey.title})
