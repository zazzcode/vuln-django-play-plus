from rest_framework.response import Response
from rest_framework.views import APIView

from reports.relations import build_relations
from workspaces.models import Survey


class GroupView(APIView):
    def get_queryset(self):
        relations = build_relations(self.request.data)
        surveys = Survey.objects.filter(is_draft=False).alias(**relations)
        for name in relations:
            surveys = surveys.filter(**{f'{name}__isnull': False})
        return surveys.distinct()

    def post(self, request):
        surveys = self.get_queryset()
        data = [
            {'id': survey.pk, 'title': survey.title}
            for survey in surveys
        ]
        return Response(data)
