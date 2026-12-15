from django.conf import settings
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
    )
    display_name = models.CharField(max_length=150)
    bio = models.TextField(blank=True)
    website = models.CharField(max_length=255, blank=True)
    theme = models.CharField(max_length=32, default='default')
    phone = models.CharField(max_length=32, blank=True)
    is_moderator = models.BooleanField(default=False)
    credits = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.display_name
