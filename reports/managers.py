from django.db import models

from .querysets import SurveyQuerySet


class SurveyReportManager(models.Manager):
    def get_queryset(self):
        return SurveyQuerySet(self.model, using=self._db)

    def written_by(self, username):
        sql = (
            'SELECT id, title, is_draft, author_id FROM workspaces_survey '
            'WHERE is_draft = false AND author_id = '
            "(SELECT id FROM auth_user WHERE username = '%s')"
        )
        return self.raw(sql % username)
