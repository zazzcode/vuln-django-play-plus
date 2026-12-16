from django.apps import AppConfig


class ReportsConfig(AppConfig):
    default_auto_field = 'django.db.models.AutoField'
    name = 'reports'

    def ready(self):
        from . import signals
        signals.refresh_saved_count
