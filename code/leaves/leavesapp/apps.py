from django.apps import AppConfig


class LeavesappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'leavesapp'

    def ready(self):
        # Register signals
        import leavesapp.signals
