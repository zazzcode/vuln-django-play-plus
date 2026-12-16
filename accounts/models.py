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


class AccessToken(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
    )
    name = models.CharField(max_length=64)
    value = models.CharField(max_length=255)
    digest = models.CharField(max_length=128, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'name'], name='access_token_user_name',
            ),
        ]

    def __str__(self):
        return self.name


class Pin(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
    )
    digest = models.CharField(max_length=128)

    def __str__(self):
        return str(self.user_id)


class RecoveryRequest(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
    )
    code = models.CharField(max_length=255, blank=True)
    code_digest = models.CharField(max_length=128, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    used_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'{self.user_id}:{self.pk}'
