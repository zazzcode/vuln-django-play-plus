from django.shortcuts import get_object_or_404

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from workspaces.models import Membership

from .serializers import (
    MembershipLabelSerializer,
    MembershipNoteSerializer,
    MembershipSerializer,
)


def update_membership(request, pk, serializer_class):
    membership = get_object_or_404(
        Membership, pk=pk, user=request.user,
    )
    serializer = serializer_class(
        membership, data=request.data, partial=True,
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    membership.refresh_from_db()
    return Response({
        'id': membership.pk,
        'role': membership.role,
        'note': membership.note,
    })


class MembershipEdit(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        return update_membership(request, pk, MembershipSerializer)


class MembershipNote(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        return update_membership(request, pk, MembershipNoteSerializer)


class MembershipLabel(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        return update_membership(request, pk, MembershipLabelSerializer)
