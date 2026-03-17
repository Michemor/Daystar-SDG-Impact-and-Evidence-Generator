from django.apps import AppConfig

class ImpactTrackerConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "impact_tracker"

    def ready(self):
        import impact_tracker.signals
