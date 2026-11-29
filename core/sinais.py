from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django.dispatch import receiver

from .auditoria import registrar


@receiver(user_logged_in)
def _login(sender, request, user, **kwargs):
    registrar("login", usuario=user, request=request)


@receiver(user_logged_out)
def _logout(sender, request, user, **kwargs):
    registrar("logout", usuario=user, request=request)


@receiver(user_login_failed)
def _login_falhou(sender, credentials, request=None, **kwargs):
    registrar("login_falhou", usuario=credentials.get("username", ""), request=request)
