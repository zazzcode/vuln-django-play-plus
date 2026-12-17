from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from workspaces.models import Survey

from .serializers import SurveyFullSerializer


class SurveyFull(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        survey = get_object_or_404(Survey, pk=pk)
        return Response(SurveyFullSerializer(survey).data)
