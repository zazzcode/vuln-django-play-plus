from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.serializers import ModelSerializer

from workspaces.models import Ballot


class BallotSerializer(ModelSerializer):
    class Meta:
        model = Ballot
        fields = ['id', 'voter', 'option', 'survey', 'note', 'cast_at']


class BallotDetail(RetrieveAPIView):
    queryset = Ballot.objects.all()
    serializer_class = BallotSerializer
    permission_classes = [IsAuthenticated]
