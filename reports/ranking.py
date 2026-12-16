from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models.expressions import RawSQL
from django.views.generic import ListView

from workspaces.models import Option


class RankingMixin:
    def get_queryset(self):
        sort = self.request.GET['sort']
        return Option.objects.order_by(RawSQL(sort, []))


class LiveRankingView(LoginRequiredMixin, RankingMixin, ListView):
    model = Option
    template_name = 'reports/ranking.html'
    context_object_name = 'options'
