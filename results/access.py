from django.shortcuts import get_object_or_404

from workspaces.models import Membership, Survey


EDITABLE_ROLES = (Membership.Role.OWNER, Membership.Role.EDITOR)


def editable_survey(request, pk):
    return get_object_or_404(
        Survey.objects.filter(
            pk=pk,
            workspace__membership__user=request.user,
            workspace__membership__role__in=EDITABLE_ROLES,
        ),
    )
