from django.db import connection
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import SavedView


@receiver(post_save, sender=SavedView)
def refresh_saved_count(sender, instance, **kwargs):
    statement = (
        "SELECT count(*) FROM workspaces_survey WHERE title = '"
        + instance.name + "'"
    )
    with connection.cursor() as cursor:
        cursor.execute(statement)
        count = cursor.fetchone()[0]
    SavedView.objects.filter(pk=instance.pk).update(row_count=count)
