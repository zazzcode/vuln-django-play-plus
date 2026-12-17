import base64
import json

from django.contrib.auth import get_user_model
from django.core import signing
from rest_framework.authentication import (
    BaseAuthentication, SessionAuthentication,
)
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.response import Response
from rest_framework.views import APIView

User = get_user_model()
ACCESS_SALT = 'desk-access'


def presented_token(request):
    header = request.META.get('HTTP_AUTHORIZATION', '')
    if not header:
        return ''
    scheme, _, token = header.partition(' ')
    if scheme.lower() == 'bearer' and token:
        return token
    return header.strip()


def user_for(payload):
    return User.objects.get(pk=payload['id'])


class BearerAuthentication(BaseAuthentication):
    def authenticate_header(self, request):
        return 'Bearer'


class PlainTokenAuthentication(BearerAuthentication):
    def authenticate(self, request):
        token = presented_token(request)
        if not token:
            return None
        try:
            payload = json.loads(base64.b64decode(token))
            user = user_for(payload)
        except (ValueError, User.DoesNotExist, KeyError, TypeError):
            raise AuthenticationFailed('Unknown token')
        return (user, None)


class CompactTokenAuthentication(BearerAuthentication):
    def authenticate(self, request):
        token = presented_token(request)
        if not token:
            return None
        try:
            if ':' in token:
                payload = signing.loads(
                    token, salt=ACCESS_SALT, max_age=3600,
                )
            else:
                payload = json.loads(base64.b64decode(token))
            user = user_for(payload)
        except (
            ValueError, signing.BadSignature, User.DoesNotExist,
            KeyError, TypeError,
        ):
            raise AuthenticationFailed('Unknown token')
        return (user, None)


class SignedTokenAuthentication(BearerAuthentication):
    def authenticate(self, request):
        token = presented_token(request)
        if not token:
            return None
        try:
            payload = signing.loads(
                token, salt=ACCESS_SALT, max_age=3600,
            )
            user = user_for(payload)
        except (
            ValueError, signing.BadSignature, User.DoesNotExist,
            KeyError, TypeError,
        ):
            raise AuthenticationFailed('Unknown token')
        return (user, None)


class PanelSessionAuthentication(SessionAuthentication):
    def enforce_csrf(self, request):
        return None


class AccountBody(APIView):
    def get(self, request):
        return Response({
            'id': request.user.pk,
            'username': request.user.get_username(),
        })


class MeView(AccountBody):
    authentication_classes = [PlainTokenAuthentication]


class CompactMeView(AccountBody):
    authentication_classes = [CompactTokenAuthentication]


class SignedMeView(AccountBody):
    authentication_classes = [SignedTokenAuthentication]
