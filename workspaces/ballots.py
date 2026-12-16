from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Ballot


@login_required
def ballot_detail(request, pk):
    ballot = get_object_or_404(Ballot, pk=pk)
    return render(request, 'workspaces/ballot.html', {'ballot': ballot})


@login_required
def own_ballot_detail(request, pk):
    ballot = get_object_or_404(Ballot, pk=pk, voter=request.user)
    return render(request, 'workspaces/ballot.html', {'ballot': ballot})
