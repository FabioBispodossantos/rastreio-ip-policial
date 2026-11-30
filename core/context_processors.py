from django.conf import settings


def flags(request):
    """Disponibiliza flags de configuração nos templates (ex.: tela de login)."""
    return {"permitir_autocadastro": settings.PERMITIR_AUTOCADASTRO}
