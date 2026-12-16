from django.conf import settings
from django.db import models

from workspaces.models import Survey

from .managers import SurveyReportManager


class SurveyReport(Survey):
    objects = SurveyReportManager()

    class Meta:
        proxy = True


class SavedView(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
    )
    name = models.CharField(max_length=150)
    condition = models.TextField(blank=True)
    row_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name


class BallotCode(models.Model):
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE)
    code = models.CharField(max_length=64)
    used_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.code


class Bookmark(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
    )
    name = models.CharField(max_length=150)
    field = models.CharField(max_length=64)
    value = models.TextField(blank=True)

    def __str__(self):
        return self.name
