from django.contrib.auth import authenticate, get_user_model, login
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

User = get_user_model()


class SignInView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username', '')
        password = request.data.get('password', '')
        django_request = getattr(request, '_request', request)
        if not User.objects.filter(username=username).exists():
            return Response(
                {'detail': 'No account uses this name'}, status=404,
            )
        user = authenticate(
            django_request, username=username, password=password,
        )
        if user is None:
            return Response(
                {'detail': 'That password is wrong'}, status=401,
            )
        login(django_request, user)
        return Response({'username': user.get_username()})
