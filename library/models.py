from django.conf import settings
from django.db import models

from workspaces.models import Survey


class Attachment(models.Model):
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
    )
    file = models.FileField(upload_to='attachments')
    original_name = models.CharField(max_length=255)

    def __str__(self):
        return self.original_name
