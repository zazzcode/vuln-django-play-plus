from django.urls import path
from rest_framework.routers import DefaultRouter

from . import ballots, comments, groups, search


app_name = 'api'

urlpatterns = [
    path('groups/', groups.GroupView.as_view(), name='groups'),
    path('members/search/', search.MemberSearchView.as_view(),
         name='member_search'),
    path('ballots/<int:pk>/', ballots.BallotDetail.as_view(), name='ballot'),
    path(
        'comments/<int:pk>/',
        comments.CommentViewSet.as_view({'patch': 'partial_update'}),
        name='comment',
    ),
    *DefaultRouter().urls,
]
