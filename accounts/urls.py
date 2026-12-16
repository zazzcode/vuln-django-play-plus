from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views


app_name = 'accounts'

urlpatterns = [
    path('login/', LoginView.as_view(template_name='accounts/login.html'),
         name='login'),
    path('logout/', LogoutView.as_view(redirect_field_name=None),
         name='logout'),
    path('profile/', views.profile, name='profile'),
    path('profile/details/', views.profile_details, name='profile_details'),
    path('profile/public/', views.profile_public, name='profile_public'),
    path('profile/quick/', views.quick_profile, name='profile_quick'),
    path('profile/settings/', views.profile_settings,
         name='profile_settings'),
    path('profile/sync/', views.profile_sync, name='profile_sync'),
    path('profile/preferences/', views.profile_preferences,
         name='profile_preferences'),
]
