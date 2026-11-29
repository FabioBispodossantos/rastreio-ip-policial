"""
Cria um LINK DE TESTE bem-humorado (já aprovado e pronto para capturar).

Uso:  python manage.py criar_link_teste

Reaproveita o caso de teste (ou cria um) e gera um link novo com destino e
finalidade de brincadeira — ótimo para demonstrar a captura sem constranger ninguém.
"""
import random
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import Caso, Link

BRINCADEIRAS = [
    ("https://www.youtube.com/watch?v=dQw4w9WgXcQ",
     "Operação 'Nunca Vou Te Abandonar': identificar quem ainda cai na pegadinha do Rick."),
    ("https://http.cat/418",
     "Vigilância do suspeito de ser um bule de chá (HTTP 418: I'm a teapot)."),
    ("https://pudim.com.br",
     "Monitoramento da quadrilha do pudim — reincidência alta no horário da sobremesa."),
    ("https://theuselessweb.com",
     "Rastreio de quem clica em link suspeito sem pensar duas vezes."),
]


class Command(BaseCommand):
    help = "Cria um link de teste bem-humorado, já aprovado e pronto para capturar."

    def _usuario(self, username, grupo):
        user, criado = User.objects.get_or_create(
            username=username, defaults={"is_staff": True})
        if criado:
            user.set_password(secrets.token_urlsafe(10))
            user.is_staff = True
            user.save()
        g = Group.objects.filter(name=grupo).first()
        if g:
            user.groups.add(g)
        return user

    def handle(self, *args, **o):
        agente = self._usuario("agente_teste", "Agente")
        chefe = self._usuario("chefe_teste", "Chefe")

        caso, _ = Caso.objects.get_or_create(
            numero_procedimento="RIF-TESTE-001/2026",
            defaults=dict(
                tipo=Caso.Tipo.RIF, unidade="Núcleo de Inteligência (TESTE)",
                descricao="Caso de demonstração do sistema.", responsavel=agente,
                decisao_numero="0700000-00.2026.8.07.0001",
                decisao_vara="Vara Criminal (fictícia — teste)",
                decisao_validade=timezone.localdate() + timedelta(days=90),
            ))

        destino, finalidade = random.choice(BRINCADEIRAS)
        link = Link.objects.create(
            caso=caso, destino=destino, finalidade=finalidade,
            validade=timezone.now() + timedelta(days=90), criado_por=agente,
            status=Link.Status.ATIVO, aprovado_por=chefe, aprovado_em=timezone.now())

        with open(settings.BASE_DIR / "LINK_DE_TESTE.txt", "w", encoding="utf-8") as f:
            f.write("LINK DE TESTE (bem-humorado) - abra no navegador:\n")
            f.write(link.url_captura + "\n\n")
            f.write("Redireciona para: " + destino + "\n")
            f.write("Finalidade (brincadeira): " + finalidade + "\n")
            f.write("Painel: " + settings.URL_BASE_CAPTURA + "/" + settings.ADMIN_PATH + "\n")

        w = self.stdout.write
        w("")
        w(self.style.SUCCESS("=" * 64))
        w(self.style.SUCCESS("  LINK DE TESTE BEM-HUMORADO CRIADO"))
        w(self.style.SUCCESS("=" * 64))
        w(self.style.MIGRATE_HEADING(f"  {link.url_captura}"))
        w(f"  Redireciona para: {destino}")
        w(f"  Finalidade: {finalidade}")
        w(f"  Painel:     {settings.URL_BASE_CAPTURA}/{settings.ADMIN_PATH}")
        w(self.style.SUCCESS("=" * 64))
