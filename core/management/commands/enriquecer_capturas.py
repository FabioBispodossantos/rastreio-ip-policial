from django.core.management.base import BaseCommand

from core.models import Captura
from core.provedor import enriquecer


class Command(BaseCommand):
    help = ("Consulta o titular (RDAP/registro.br) das capturas que ainda não têm consulta "
            "bem-sucedida. Pode ser agendado no Agendador de Tarefas do Windows ou no cron.")

    def add_arguments(self, parser):
        parser.add_argument("--incluir-robos", action="store_true",
                            help="também consulta acessos marcados como robô/pré-visualização")
        parser.add_argument("--limite", type=int, default=200)

    def handle(self, *args, **o):
        qs = Captura.objects.exclude(consultas_provedor__sucesso=True).order_by("id")
        if not o["incluir_robos"]:
            qs = qs.filter(provavel_robo=False)
        ok = falha = 0
        for cap in qs[: o["limite"]]:
            c = enriquecer(cap, usuario="sistema")
            if c is None:
                self.stdout.write(self.style.WARNING("CONSULTA_RDAP_ATIVA=False — nada feito."))
                return
            if c.sucesso:
                ok += 1
                self.stdout.write(f"{cap.ip:<40} {c.titular_nome} {c.titular_documento}")
            else:
                falha += 1
                self.stdout.write(self.style.ERROR(f"{cap.ip:<40} FALHA: {c.erro[:150]}"))
        self.stdout.write(self.style.SUCCESS(f"Concluído: {ok} sucesso(s), {falha} falha(s)."))
