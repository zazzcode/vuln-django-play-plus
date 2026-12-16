from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render
from django.template import Context, Template, engines

from .views import selected_survey


def render_subject(subject, user, survey):
    template = engines['django'].from_string('Hello ' + subject)
    return template.render({'user': user, 'survey': survey})


@login_required
def preview_invitation(request):
    body = request.POST.get('body', '')
    user = request.user
    survey = selected_survey(request)
    rendered = Template(body).render(
        Context({'user': user, 'survey': survey}),
    )
    return HttpResponse(rendered)


@login_required
def invitation_subject(request):
    subject = request.POST.get('subject', '')
    survey = selected_survey(request)
    rendered = render_subject(subject, request.user, survey)
    return HttpResponse(rendered)


@login_required
def compose_invitation(request):
    body = request.POST.get('body', '')
    return render(request, 'discussion/invitation.html', {
        'survey': selected_survey(request),
        'body': body,
    })
