"""
Cria dados de teste e um LINK DE TESTE já aprovado e pronto para capturar.

Uso:  python manage.py criar_dados_teste

- Cria um superusuário 'admin' (senha aleatória salva em CREDENCIAIS_TESTE.txt).
- Cria um agente e um chefe de teste.
- Cria um caso com decisão judicial fictícia vigente.
- Cria um link e o aprova como chefe (respeitando a regra de que quem cria não aprova).
- Imprime o endereço do link de teste.

ATENÇÃO: destinado apenas a demonstração/homologação local. Não use em produção.
"""
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import Caso, Link


class Command(BaseCommand):
    help = "Cria usuários, caso e um link de teste já aprovado (demonstração local)."

    def _usuario(self, username, grupo, **extra):
        user, criado = User.objects.get_or_create(username=username, defaults=extra)
        if criado:
            user.set_password(secrets.token_urlsafe(10))
            user.is_staff = True
            user.save()
        g = Group.objects.filter(name=grupo).first()
        if g:
            user.groups.add(g)
        return user, criado

    def handle(self, *args, **o):
        linhas = []

        # Superusuário admin
        admin, novo = User.objects.get_or_create(
            username="admin", defaults={"is_staff": True, "is_superuser": True})
        if novo:
            senha = secrets.token_urlsafe(10)
            admin.set_password(senha)
            admin.is_staff = admin.is_superuser = True
            admin.save()
            linhas.append(f"admin / {senha}   (acesso total)")

        agente, _ = self._usuario("agente_teste", "Agente")
        chefe, _ = self._usuario("chefe_teste", "Chefe")

        caso, _ = Caso.objects.get_or_create(
            numero_procedimento="RIF-TESTE-001/2026",
            defaults=dict(
                tipo=Caso.Tipo.RIF, unidade="Núcleo de Inteligência (TESTE)",
                descricao="Caso criado automaticamente para demonstração do sistema.",
                responsavel=agente,
                decisao_numero="0700000-00.2026.8.07.0001",
                decisao_vara="Vara Criminal (fictícia — teste)",
                decisao_validade=timezone.localdate() + timedelta(days=90),
            ))

        link = Link.objects.filter(caso=caso).first()
        if link is None:
            link = Link.objects.create(
                caso=caso, destino="https://www.gov.br/pf/pt-br",
                finalidade="Link de teste do sistema (demonstração).",
                validade=timezone.now() + timedelta(days=90), criado_por=agente)
        if link.status != Link.Status.ATIVO:
            link.status = Link.Status.ATIVO
            link.aprovado_por = chefe
            link.aprovado_em = timezone.now()
            link.save()

        # Grava credenciais num arquivo (não aparece no histórico do terminal)
        if linhas:
            caminho = settings.BASE_DIR / "CREDENCIAIS_TESTE.txt"
            with open(caminho, "w", encoding="utf-8") as f:
                f.write("CREDENCIAIS DE TESTE (apague após a demonstração)\n")
                f.write("Painel: " + settings.URL_BASE_CAPTURA + "/" + settings.ADMIN_PATH + "\n\n")
                f.write("\n".join(linhas) + "\n")
                f.write("\nagente_teste e chefe_teste: senhas aleatórias; "
                        "redefina em Usuários pelo admin, se precisar entrar com eles.\n")

        # Grava o link de teste num arquivo (para leitura/conferência externa)
        with open(settings.BASE_DIR / "LINK_DE_TESTE.txt", "w", encoding="utf-8") as f:
            f.write("LINK DE TESTE - abra no navegador para gerar uma captura:\n")
            f.write(link.url_captura + "\n\n")
            f.write("Painel: " + settings.URL_BASE_CAPTURA + "/" + settings.ADMIN_PATH + "\n")
            f.write("Login admin: senha em CREDENCIAIS_TESTE.txt\n")
            f.write("Status do link: " + link.get_status_display() + "\n")
            f.write("Pode capturar agora? " + ("SIM" if link.pode_capturar() else "NAO") + "\n")

        w = self.stdout.write
        w("")
        w(self.style.SUCCESS("=" * 64))
        w(self.style.SUCCESS("  DADOS DE TESTE CRIADOS"))
        w(self.style.SUCCESS("=" * 64))
        w(f"  Painel:  {settings.URL_BASE_CAPTURA}/{settings.ADMIN_PATH}")
        if linhas:
            w(f"  Login:   admin   (senha em CREDENCIAIS_TESTE.txt)")
        else:
            w("  Login:   admin   (já existia; senha anterior)")
        w("")
        w(self.style.SUCCESS("  >>> LINK DE TESTE (abra no navegador para gerar uma captura):"))
        w(self.style.MIGRATE_HEADING(f"      {link.url_captura}"))
        w("")
        w("  Depois de abrir o link, veja a captura no painel em Capturas,")
        w("  e gere o PDF na coluna 'relatório' da lista de Links.")
        w(self.style.SUCCESS("=" * 64))
