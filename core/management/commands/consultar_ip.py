"""
Consulta avulsa de um IP pelo terminal (substitui os testes feitos no CMD):

    python manage.py consultar_ip 200.160.2.3
    python manage.py consultar_ip 200.160.2.3 --json

Não grava nada no banco; para registro com valor probatório, use as capturas.
"""
import json

from django.core.management.base import BaseCommand, CommandError

from core.provedor import consultar_rdap
from core.utils import geolocalizar


class Command(BaseCommand):
    help = "Consulta avulsa: geolocalização offline + titular do bloco IP (RDAP)."

    def add_arguments(self, parser):
        parser.add_argument("ip")
        parser.add_argument("--json", action="store_true", help="saída em JSON completo")
        parser.add_argument("--sem-rdap", action="store_true", help="só geolocalização offline")

    def handle(self, *args, **o):
        ip = o["ip"].strip()
        geo = geolocalizar(ip)
        if "erro" in geo:
            raise CommandError(geo["erro"])
        rdap, erro = None, None
        if not o["sem_rdap"]:
            try:
                rdap = consultar_rdap(ip, geo.get("pais_iso"))
            except Exception as e:
                erro = str(e)

        if o["json"]:
            self.stdout.write(json.dumps({"ip": ip, "geo": geo, "rdap": rdap, "erro_rdap": erro},
                                         ensure_ascii=False, indent=2, default=str))
            return

        w = self.stdout.write
        w(self.style.MIGRATE_HEADING(f"\nIP {ip}"))
        w("— Geolocalização (offline, aproximada) —")
        for k, v in geo.items():
            w(f"  {k:<18} {v}")
        if rdap:
            w("— Titular do bloco (RDAP) —")
            for rotulo, chave in [("Titular", "titular_nome"), ("CNPJ/doc.", "titular_documento"),
                                  ("Representante", "representante_legal"), ("Bloco", "bloco"),
                                  ("Rede", "nome_rede"), ("ASN", "asn"), ("País", "pais"),
                                  ("Endereço", "endereco"), ("E-mail abuso", "email_abuso"),
                                  ("Registrado em", "registro_em"), ("Alterado em", "alterado_em"),
                                  ("Fonte", "fonte_url"), ("SHA-256 resp.", "hash_resposta")]:
                if rdap.get(chave):
                    w(f"  {rotulo:<18} {rdap[chave]}")
        elif erro:
            w(self.style.ERROR(f"RDAP falhou: {erro}"))
        w("")
        w("Lembrete: para identificar o assinante é necessária ordem judicial ao provedor, "
          "informando IP + porta de origem + data/hora com fuso (Lei 12.965/2014, arts. 10 e 22).")
