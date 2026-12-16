from django.shortcuts import get_object_or_404

from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from workspaces.models import Survey
from workspaces.surveys import can_edit

from .serializers import SurveyMoveSerializer


class SurveyMove(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        survey = get_object_or_404(Survey, pk=pk)
        if not can_edit(request.user, survey.workspace):
            raise PermissionDenied
        serializer = SurveyMoveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        survey.workspace = serializer.validated_data['workspace']
        survey.save(update_fields=['workspace'])
        return Response({
            'id': survey.pk,
            'workspace': survey.workspace_id,
        })
