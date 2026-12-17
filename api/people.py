from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.serializers.json import DjangoJSONEncoder
from django.forms.models import model_to_dict
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import PersonCardSerializer

User = get_user_model()


@login_required
def person(request, pk):
    user = get_object_or_404(User, pk=pk)
    return JsonResponse(model_to_dict(user), encoder=DjangoJSONEncoder)


class PersonCard(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        return Response(PersonCardSerializer(user).data)
