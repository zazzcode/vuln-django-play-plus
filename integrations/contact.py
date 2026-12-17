from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.clickjacking import xframe_options_exempt
from django.views.decorators.csrf import csrf_exempt

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from api.authentication import PanelSessionAuthentication


def save_address(user, address):
    profile = user.profile
    if address:
        profile.phone = address
        profile.save(update_fields=['phone'])
    return profile.phone


@csrf_exempt
@login_required
def change_contact(request):
    address = request.POST.get('address', '')
    phone = save_address(request.user, address)
    return JsonResponse({'phone': phone})


class ContactUpdate(APIView):
    authentication_classes = [PanelSessionAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        address = request.data.get('address', '')
        phone = save_address(request.user, address)
        return Response({'phone': phone})


@xframe_options_exempt
@login_required
def contact_form(request):
    return render(request, 'integrations/contact.html')


@login_required
def consent(request):
    return render(request, 'integrations/consent.html')
