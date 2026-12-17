from django.contrib import admin

from .models import AccessToken, Pin, Profile, RecoveryRequest

admin.site.register(Profile)
admin.site.register(AccessToken)
admin.site.register(Pin)
admin.site.register(RecoveryRequest)
