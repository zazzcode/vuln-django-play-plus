from django.urls import path
from rest_framework.routers import DefaultRouter

from . import groups, search


app_name = 'api'

urlpatterns = [
    path('groups/', groups.GroupView.as_view(), name='groups'),
    path('members/search/', search.MemberSearchView.as_view(),
         name='member_search'),
    *DefaultRouter().urls,
]
