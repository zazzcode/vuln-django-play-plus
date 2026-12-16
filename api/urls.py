from django.urls import path
from rest_framework.routers import DefaultRouter

from . import groups


app_name = 'api'

urlpatterns = [
    path('groups/', groups.GroupView.as_view(), name='groups'),
    *DefaultRouter().urls,
]
