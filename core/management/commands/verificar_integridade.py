from django.core.management.base import BaseCommand

from core.models import Auditoria, Captura, ConsultaProvedor
from core.utils import HASH_INICIAL


class Command(BaseCommand):
    help = "Verifica a cadeia de hashes de Capturas, Consultas RDAP e Auditoria (detecta adulteração no banco)."

    def _verificar(self, modelo):
        anterior = HASH_INICIAL
        problemas = []
        total = 0
        for reg in modelo.objects.order_by("id").iterator():
            total += 1
            if reg.hash_anterior != anterior:
                problemas.append(f"id {reg.id}: elo quebrado (registro removido ou inserido)")
            if not reg.integro():
                problemas.append(f"id {reg.id}: conteúdo alterado")
            anterior = reg.hash_registro
        return total, problemas

    def handle(self, *args, **opts):
        ok_geral = True
        for modelo in (Captura, ConsultaProvedor, Auditoria):
            total, problemas = self._verificar(modelo)
            nome = modelo._meta.verbose_name_plural
            if problemas:
                ok_geral = False
                self.stdout.write(self.style.ERROR(f"{nome}: {len(problemas)} problema(s) em {total}"))
                for p in problemas:
                    self.stdout.write(f"  - {p}")
            else:
                self.stdout.write(self.style.SUCCESS(f"{nome}: {total} registros íntegros"))
        if not ok_geral:
            raise SystemExit(1)
