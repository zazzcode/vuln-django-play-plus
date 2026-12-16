import string

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse


@login_required
def preview_notice(request):
    text = request.POST.get('text', '')
    user = request.user
    return HttpResponse(text.format(user=user), content_type='text/plain')


@login_required
def batch_notices(request):
    user = request.user
    texts = request.POST.get('text', '').splitlines() or ['']
    lines = [text.format_map({'user': user}) for text in texts]
    return HttpResponse('\n'.join(lines), content_type='text/plain')


@login_required
def fill_notice(request):
    text = request.POST.get('text', '')
    name = request.user.username
    rendered = string.Template(text).safe_substitute(name=name)
    return HttpResponse(rendered, content_type='text/plain')
