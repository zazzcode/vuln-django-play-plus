from django.db.models import Q
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import Profile


class MemberSearchView(APIView):
    def get_queryset(self):
        query = Q()
        for key, value in self.request.data.items():
            query &= Q(**{key: value})
        return Profile.objects.filter(query)

    def post(self, request):
        profiles = [
            {
                'id': profile.pk,
                'display_name': profile.display_name,
            }
            for profile in self.get_queryset()
        ]
        return Response(profiles)
