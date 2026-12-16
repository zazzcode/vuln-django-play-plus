from django.contrib.auth import get_user_model
from rest_framework import serializers

from workspaces.models import Membership, Workspace

User = get_user_model()


class SurveyMoveSerializer(serializers.Serializer):
    workspace = serializers.PrimaryKeyRelatedField(
        queryset=Workspace.objects.all(),
    )


class MembershipSerializer(serializers.ModelSerializer):
    class Meta:
        model = Membership
        fields = '__all__'


class MembershipNoteSerializer(serializers.ModelSerializer):
    role = serializers.CharField()

    class Meta:
        model = Membership
        fields = ['role', 'note']
        read_only_fields = ['role']


class MembershipLabelSerializer(serializers.ModelSerializer):
    role = serializers.CharField(read_only=True)

    class Meta:
        model = Membership
        fields = ['role', 'note']


class UserCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'password']
