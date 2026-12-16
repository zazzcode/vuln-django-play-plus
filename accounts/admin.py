from django.contrib import admin

from .models import AccessToken, Profile, RecoveryRequest

admin.site.register(Profile)
admin.site.register(AccessToken)
admin.site.register(RecoveryRequest)
