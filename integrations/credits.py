from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import Profile
from accounts.views import profile_for

from .models import CreditClaim


@login_required
@require_POST
def spend_credit(request):
    profile = profile_for(request.user)
    if profile.credits > 0:
        profile.credits = profile.credits - 1
        profile.save()
        return JsonResponse({'spent': True, 'credits': profile.credits})
    return JsonResponse(
        {'spent': False, 'credits': profile.credits}, status=409,
    )


@login_required
@require_POST
def claim_bonus(request):
    today = timezone.localdate()
    claimed = CreditClaim.objects.filter(
        user=request.user, created_at__date=today,
    ).exists()
    if claimed:
        return JsonResponse({'claimed': False}, status=409)
    CreditClaim.objects.create(user=request.user)
    return JsonResponse({'claimed': True})


@login_required
@require_POST
def use_credit(request):
    profile = profile_for(request.user)
    spent = Profile.objects.filter(
        pk=profile.pk, credits__gt=0,
    ).update(credits=F('credits') - 1)
    profile.refresh_from_db()
    if not spent:
        return JsonResponse(
            {'spent': False, 'credits': profile.credits}, status=409,
        )
    return JsonResponse({'spent': True, 'credits': profile.credits})
