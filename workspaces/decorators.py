from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import Membership


def any_owner(view):
    @login_required
    @wraps(view)
    def wrapper(request, slug, *args, **kwargs):
        owner = Membership.objects.filter(
            user=request.user,
            role=Membership.Role.OWNER,
        ).exists()
        if not owner:
            raise PermissionDenied
        return view(request, slug, *args, **kwargs)
    return wrapper


def owner_of(view):
    @login_required
    @wraps(view)
    def wrapper(request, slug, *args, **kwargs):
        membership = Membership.objects.filter(
            user=request.user,
            workspace__slug=slug,
            role=Membership.Role.OWNER,
        ).first()
        if membership is None:
            raise PermissionDenied
        return view(request, membership, *args, **kwargs)
    return wrapper
