from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.generic import RedirectView


ALLOWED_RETURN_HOSTS = {'testserver', '127.0.0.1', 'localhost'}


@login_required
def leave(request):
    return redirect(request.GET.get('next', '/'))


class BackView(LoginRequiredMixin, RedirectView):
    def get_redirect_url(self, *args, **kwargs):
        target = self.request.GET.get('next', '/')
        if target.startswith('/'):
            return target
        return '/'


@login_required
def return_to(request):
    target = request.GET.get('next', '/')
    if url_has_allowed_host_and_scheme(
        target, allowed_hosts=ALLOWED_RETURN_HOSTS,
    ):
        return redirect(target)
    return redirect('/')
