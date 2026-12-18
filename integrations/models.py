from django.conf import settings
from django.db import models

from discussion.models import Comment
from workspaces.models import Workspace


class Webhook(models.Model):
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE)
    url = models.URLField()

    def __str__(self):
        return self.url


class LinkPreview(models.Model):
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE)
    url = models.URLField()
    title = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.title or self.url


class CreditClaim(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user_id}:{self.pk}'
