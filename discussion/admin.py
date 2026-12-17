from django.contrib import admin

from .models import CertificateLayout, Comment

admin.site.register(Comment)
admin.site.register(CertificateLayout)
