from django.contrib.auth.views import redirect_to_login


class ManageAreaMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (
            request.path.startswith('/workspaces/manage/')
            and request.method == 'POST'
            and not request.user.is_staff
        ):
            return redirect_to_login(request.get_full_path())
        return self.get_response(request)
