from django.contrib import admin

from .models import AccessToken, Profile

admin.site.register(Profile)
admin.site.register(AccessToken)
