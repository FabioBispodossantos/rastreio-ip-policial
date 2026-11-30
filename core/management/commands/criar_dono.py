"""
Cria a conta de DONO do sistema (superusuário), seguindo as regras de criação:
- nome de usuário válido (letras, números e @/./+/-/_);
- senha forte, gerada aleatoriamente e validada pelas mesmas regras do sistema
  (mínimo 12 caracteres, não numérica, não comum, não parecida com o usuário).

Uso:
  python manage.py criar_dono
  python manage.py criar_dono --usuario fabio.bispo --email fabio@pcdf.gov.br --nome "Fábio Bispo dos Santos"
  python manage.py criar_dono --resetar-senha        (se a conta já existir)

A senha é salva em CREDENCIAIS_DONO.txt (apague após o primeiro acesso) — nunca
aparece no histórico do terminal nem é enviada a lugar nenhum.
"""
import secrets
import string

from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError


def gerar_senha(n=16):
    alfabeto = string.ascii_letters + string.digits
    while True:
        s = "".join(secrets.choice(alfabeto) for _ in range(n))
        if (any(c.islower() for c in s) and any(c.isupper() for c in s)
                and any(c.isdigit() for c in s)):
            return s


class Command(BaseCommand):
    help = "Cria a conta de dono do sistema (superusuário) com senha forte."

    def add_arguments(self, parser):
        parser.add_argument("--usuario", default="fabio.bispo")
        parser.add_argument("--email", default="")
        parser.add_argument("--nome", default="Fábio Bispo dos Santos")
        parser.add_argument("--resetar-senha", action="store_true",
                            help="se a conta já existir, gera uma nova senha")

    def handle(self, *args, **o):
        usuario = o["usuario"].strip()
        existente = User.objects.filter(username=usuario).first()

        if existente and not o["resetar_senha"]:
            # Apenas promove a superusuário, sem mexer na senha.
            existente.is_staff = existente.is_superuser = existente.is_active = True
            if o["email"]:
                existente.email = o["email"]
            if o["nome"]:
                existente.first_name = o["nome"]
            existente.save()
            self.stdout.write(self.style.WARNING(
                f"Usuário '{usuario}' já existia — promovido a dono (superusuário). "
                f"Senha mantida. Use --resetar-senha para gerar uma nova."))
            return

        # Gera e valida a senha segundo as regras do sistema
        user = existente or User(username=usuario)
        user.email = o["email"]
        user.first_name = o["nome"]
        user.is_staff = user.is_superuser = user.is_active = True
        for _ in range(20):
            senha = gerar_senha()
            try:
                validate_password(senha, user)
                break
            except ValidationError:
                continue
        else:
            raise CommandError("Não foi possível gerar uma senha válida; tente de novo.")
        user.set_password(senha)
        user.save()

        caminho = settings.BASE_DIR / "CREDENCIAIS_DONO.txt"
        with open(caminho, "w", encoding="utf-8") as f:
            f.write("CONTA DE DONO DO SISTEMA (apague este arquivo após o primeiro acesso)\n\n")
            f.write(f"Painel:  {settings.URL_BASE_CAPTURA}/{settings.ADMIN_PATH}\n")
            f.write(f"Usuário: {usuario}\n")
            f.write(f"Senha:   {senha}\n\n")
            f.write("1) Entre no painel com esses dados.\n")
            f.write("2) Clique em 'ALTERAR SENHA' (topo) e defina uma senha sua.\n")
            if not o["email"]:
                f.write("3) Em Usuários, abra sua conta e preencha o e-mail "
                        "(necessário para recuperar a senha).\n")
            f.write("4) Apague este arquivo.\n")

        w = self.stdout.write
        w("")
        w(self.style.SUCCESS("=" * 60))
        w(self.style.SUCCESS("  CONTA DE DONO CRIADA (superusuário)"))
        w(self.style.SUCCESS("=" * 60))
        w(f"  Usuário: {usuario}")
        w(f"  Senha:   salva em CREDENCIAIS_DONO.txt")
        w(f"  Painel:  {settings.URL_BASE_CAPTURA}/{settings.ADMIN_PATH}")
        w("  Troque a senha no primeiro acesso (botão ALTERAR SENHA).")
        w(self.style.SUCCESS("=" * 60))
