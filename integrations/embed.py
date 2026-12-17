from django.shortcuts import get_object_or_404, render
from django.views.decorators.clickjacking import xframe_options_exempt

from workspaces.models import Survey


@xframe_options_exempt
def embedded_result(request, survey_id):
    survey = get_object_or_404(Survey, pk=survey_id, is_draft=False)
    return render(request, 'integrations/embed.html', {'survey': survey})
