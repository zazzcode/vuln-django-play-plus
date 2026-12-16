from django.urls import path

from . import groups


app_name = 'reports'

urlpatterns = [
    path('groups/', groups.option_groups, name='groups'),
    path('groups/preset/', groups.preset_groups, name='preset_groups'),
]
