from rest_framework import serializers

from workspaces.models import Membership, Workspace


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
