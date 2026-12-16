from rest_framework import serializers

from workspaces.models import Workspace


class SurveyMoveSerializer(serializers.Serializer):
    workspace = serializers.PrimaryKeyRelatedField(
        queryset=Workspace.objects.all(),
    )
