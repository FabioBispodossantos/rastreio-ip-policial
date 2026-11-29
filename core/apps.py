from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "core"
    verbose_name = "Captura de IP"

    def ready(self):
        from . import sinais  # noqa: F401  (registra auditoria de login)
