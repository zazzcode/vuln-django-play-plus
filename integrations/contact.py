from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import render
from django.views.decorators.clickjacking import xframe_options_exempt
from django.views.decorators.csrf import csrf_exempt

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.views import profile_for
from api.authentication import PanelSessionAuthentication


def save_address(user, address):
    profile = profile_for(user)
    limit = profile._meta.get_field('phone').max_length
    if len(address) > limit:
        return None
    if address:
        profile.phone = address
        profile.save(update_fields=['phone'])
    return profile.phone


def address_response(user, address):
    phone = save_address(user, address)
    if phone is None:
        return HttpResponseBadRequest('Unknown address.')
    return JsonResponse({'phone': phone})


@csrf_exempt
@login_required
def change_contact(request):
    address = request.POST.get('address', '')
    return address_response(request.user, address)


class ContactUpdate(APIView):
    authentication_classes = [PanelSessionAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        address = request.data.get('address', '')
        if not isinstance(address, str):
            return Response({'phone': ''}, status=400)
        phone = save_address(request.user, address)
        if phone is None:
            return Response({'phone': ''}, status=400)
        return Response({'phone': phone})


def contact_context(user):
    return {'phone': profile_for(user).phone}


@xframe_options_exempt
@login_required
def contact_form(request):
    return render(
        request, 'integrations/contact.html', contact_context(request.user),
    )


@login_required
def consent(request):
    return render(
        request, 'integrations/consent.html', contact_context(request.user),
    )
