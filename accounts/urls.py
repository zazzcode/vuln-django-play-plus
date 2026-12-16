from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import passcodes, tokens, views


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
    path('passcodes/', passcodes.set_passcode, name='passcodes'),
    path('passcodes/kiosk/', passcodes.set_kiosk_passcode,
         name='passcodes_kiosk'),
    path('passcodes/desk/', passcodes.set_desk_passcode,
         name='passcodes_desk'),
    path('register/', views.register, name='register'),
    path('join/', views.join, name='join'),
    path('tokens/check/', tokens.check_token, name='token_check'),
    path('tokens/device/', tokens.check_device, name='token_device'),
    path('tokens/verify/', tokens.verify_token, name='token_verify'),
]
