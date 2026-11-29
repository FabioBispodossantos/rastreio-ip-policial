from .models import Auditoria
from .utils import extrair_ip_porta


def registrar(acao, usuario=None, objeto="", detalhes=None, request=None):
    """Grava uma linha imutável na trilha de auditoria."""
    ip_agente = ""
    if request is not None:
        ip, porta = extrair_ip_porta(request)
        ip_agente = f"{ip}:{porta}" if porta else ip
        if usuario is None and getattr(request, "user", None) and request.user.is_authenticated:
            usuario = request.user
    nome = getattr(usuario, "username", usuario) or ""
    return Auditoria.objects.create(
        usuario=str(nome), acao=acao, objeto=str(objeto)[:200],
        detalhes=detalhes or {}, ip_agente=ip_agente,
    )
