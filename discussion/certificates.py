import jinja2
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404, HttpResponse
from django.views.generic import TemplateView

from .models import CertificateLayout
from .views import selected_survey


LAYOUTS = {
    'standard': 'Certificate for {{ name }}',
    'short': '{{ name }}',
}


@login_required
def preview_certificate(request):
    layout = request.POST.get('layout', '')
    name = request.POST.get('name', '')
    document = jinja2.Environment().from_string(layout).render(name=name)
    return HttpResponse(document)


class StoredCertificate(LoginRequiredMixin, TemplateView):
    template_name = 'discussion/certificate.html'
    http_method_names = ['post']

    def post(self, request, *args, **kwargs):
        return self.render_to_response(self.get_context_data())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        survey = selected_survey(self.request)
        layout = CertificateLayout.objects.filter(
            survey=survey,
        ).order_by('-pk').first()
        if layout is None:
            raise Http404()
        name = self.request.POST.get('name', '')
        rendered = jinja2.Environment().from_string(layout.body)
        context['document'] = rendered.render(name=name)
        return context


@login_required
def print_certificate(request):
    name = request.POST.get('name', '')
    key = request.POST.get('layout', 'standard')
    layout = LAYOUTS.get(key, LAYOUTS['standard'])
    env = jinja2.Environment(autoescape=True)
    document = env.from_string(layout).render(name=name)
    return HttpResponse(document)
