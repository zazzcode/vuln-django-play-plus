from django.contrib.auth.decorators import login_required
from django.http import FileResponse, HttpResponseBadRequest

from .forms import PictureForm


@login_required
def upload_picture(request):
    form = PictureForm(request.POST, request.FILES)
    if not form.is_valid():
        return HttpResponseBadRequest('Unknown picture.')
    upload = form.cleaned_data['file']
    return FileResponse(upload, content_type=form.served_type)
