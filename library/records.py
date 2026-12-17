from django.shortcuts import get_object_or_404

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import StoredView


class StoredViewEdit(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        item = get_object_or_404(StoredView, pk=pk, owner=request.user)
        name = request.data.get('name')
        if isinstance(name, str) and name:
            item.name = name
        if 'state' in request.data:
            item.state = request.data['state']
        item.save()
        item.refresh_from_db()
        return Response({'id': item.pk, 'name': item.name})
