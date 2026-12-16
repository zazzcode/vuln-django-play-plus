from django.shortcuts import get_object_or_404
from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import BasePermission
from rest_framework.response import Response
from rest_framework.serializers import ModelSerializer
from rest_framework.views import APIView

from workspaces.models import Membership, Workspace


class WorkspaceSerializer(ModelSerializer):
    class Meta:
        model = Workspace
        fields = ['id', 'name', 'slug', 'description']


class IsMember(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        return Membership.objects.filter(
            user=request.user, workspace=obj,
        ).exists()


class WorkspaceReport(RetrieveAPIView):
    permission_classes = [IsMember]
    serializer_class = WorkspaceSerializer
    queryset = Workspace.objects.all()

    def get_object(self):
        return get_object_or_404(Workspace, pk=self.kwargs['pk'])


class WorkspaceExport(APIView):
    permission_classes = [IsMember]

    def get(self, request, pk):
        workspace = get_object_or_404(Workspace, pk=pk)
        return Response(WorkspaceSerializer(workspace).data)


class WorkspaceStats(RetrieveAPIView):
    permission_classes = [IsMember]
    serializer_class = WorkspaceSerializer
    queryset = Workspace.objects.all()

    def get_object(self):
        obj = get_object_or_404(Workspace, pk=self.kwargs['pk'])
        self.check_object_permissions(self.request, obj)
        return obj
