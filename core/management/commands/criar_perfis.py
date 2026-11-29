from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

PERFIS = {
    "Agente": [
        "add_caso", "change_caso", "view_caso",
        "add_link", "change_link", "view_link",
        "view_captura", "view_consultaprovedor",
    ],
    "Chefe": [
        "add_caso", "change_caso", "view_caso", "ver_todos_casos",
        "add_link", "change_link", "view_link", "aprovar_link", "gerar_relatorio",
        "view_captura", "view_consultaprovedor",
    ],
    "Auditor": [
        "view_caso", "ver_todos_casos", "view_link", "view_captura", "view_consultaprovedor",
        "view_auditoria",
    ],
}


class Command(BaseCommand):
    help = "Cria/atualiza os grupos Agente, Chefe e Auditor com as permissões adequadas."

    def handle(self, *args, **opts):
        for nome, codigos in PERFIS.items():
            grupo, _ = Group.objects.get_or_create(name=nome)
            perms = Permission.objects.filter(content_type__app_label="core", codename__in=codigos)
            faltando = set(codigos) - set(perms.values_list("codename", flat=True))
            if faltando:
                self.stderr.write(f"Permissões não encontradas (rode migrate): {faltando}")
            grupo.permissions.set(perms)
            self.stdout.write(self.style.SUCCESS(f"Perfil '{nome}': {perms.count()} permissões"))
        self.stdout.write("Lembre-se: marque 'Membro da equipe' (is_staff) nos usuários para "
                          "que acessem o painel.")
