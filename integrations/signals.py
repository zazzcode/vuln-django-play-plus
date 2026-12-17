from urllib.request import urlopen

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import LinkPreview


@receiver(post_save, sender=LinkPreview)
def fetch_preview(sender, instance, created, **kwargs):
    if not created or instance.title:
        return
    try:
        with urlopen(instance.url, timeout=2) as response:
            title = response.read(200).decode('utf-8', 'replace')
    except Exception:
        return
    LinkPreview.objects.filter(pk=instance.pk).update(title=title)
