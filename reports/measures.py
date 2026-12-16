from django.db.models import F, Func

from workspaces.models import Option


def option_measure(measure):
    return Option.objects.annotate(
        value=Func(F('votes'), function=measure),
    )
