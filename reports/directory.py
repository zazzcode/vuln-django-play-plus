from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render
from django.views.generic import ListView

from accounts.models import Profile


MEMBER_FIELDS = ('display_name', 'theme')
PEOPLE_FIELDS = ('display_name', 'theme', 'bio')


@login_required
def member_directory(request):
    profiles = Profile.objects.filter(**request.GET.dict())
    return render(request, 'reports/members.html', {'profiles': profiles})


@login_required
def member_find(request):
    allowed = {
        key: value
        for key, value in request.GET.dict().items()
        if key in MEMBER_FIELDS
    }
    profiles = Profile.objects.filter(**allowed)
    return render(request, 'reports/members.html', {'profiles': profiles})


@login_required
def people_fields(request):
    rows = Profile.objects.values(*request.GET.getlist('fields'))
    return render(request, 'reports/people.html', {'rows': rows})


@login_required
def people_columns(request):
    chosen = [
        name for name in request.GET.getlist('fields')
        if name in PEOPLE_FIELDS
    ]
    rows = Profile.objects.values(*(chosen or PEOPLE_FIELDS))
    return render(request, 'reports/people.html', {'rows': rows})


class PeopleSortedView(LoginRequiredMixin, ListView):
    model = Profile
    template_name = 'reports/people_sorted.html'
    context_object_name = 'people'

    def get_ordering(self):
        return self.request.GET.get('sort', 'display_name')
