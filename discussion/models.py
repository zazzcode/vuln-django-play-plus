from django.conf import settings
from django.db import models
from django.utils.html import format_html
from django.utils.safestring import mark_safe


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

    @property
    def as_html(self):
        return mark_safe(f'<p>{self.body}</p>')

    @property
    def as_paragraph(self):
        return format_html('<p>{}</p>', self.body)


class CertificateLayout(models.Model):
    survey = models.ForeignKey('workspaces.Survey', on_delete=models.CASCADE)
    body = models.TextField()

    def __str__(self):
        return f'Layout for {self.survey}'
