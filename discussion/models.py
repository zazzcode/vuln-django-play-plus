from django.conf import settings
from django.db import models


class Comment(models.Model):
    survey = models.ForeignKey('workspaces.Survey', on_delete=models.CASCADE)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
    )
    body = models.TextField()
    is_hidden = models.BooleanField(default=False)
    created_at = models.DateTimeField()

    def __str__(self):
        return f'Comment by {self.author} on {self.survey}'
