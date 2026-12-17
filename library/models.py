from django.conf import settings
from django.db import models

from workspaces.models import Survey

from .fields import StateField
from .validators import code_validator


class Attachment(models.Model):
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
    )
    file = models.FileField(upload_to='attachments')
    original_name = models.CharField(max_length=255)

    def __str__(self):
        return self.original_name


class StoredView(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
    )
    name = models.CharField(max_length=150)
    state = StateField(blank=True, default='')

    def __str__(self):
        return self.name


class ShareCode(models.Model):
    value = models.CharField(max_length=80, validators=[code_validator])

    def __str__(self):
        return self.value
