"""
Modelos do sistema.

Princípios:
- Nenhum link existe sem um Caso (procedimento formal).
- Link só captura depois de aprovado por outra pessoa (superior) e,
  se exigido, com decisão judicial vigente.
- Capturas e Auditoria são registros encadeados por hash (SHA-256):
  não podem ser alterados nem apagados pelo sistema; qualquer
  adulteração direta no banco quebra a cadeia e é detectada pelo
  comando `python manage.py verificar_integridade`.
"""
import secrets

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.db import models, transaction
from django.utils import timezone

from .utils import HASH_INICIAL, calcular_hash


def gerar_token():
    return secrets.token_urlsafe(12)


# ---------------------------------------------------------------------------
# Base para registros imutáveis encadeados
# ---------------------------------------------------------------------------
class RegistroEncadeado(models.Model):
    hash_anterior = models.CharField(max_length=64, editable=False)
    hash_registro = models.CharField(max_length=64, editable=False, unique=True)

    class Meta:
        abstract = True

    def dados_para_hash(self):  # pragma: no cover - implementado nas subclasses
        raise NotImplementedError

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise PermissionDenied("Registros encadeados não podem ser alterados.")
        with transaction.atomic():
            ultimo = (type(self).objects.select_for_update()
                      .order_by("-id").values_list("hash_registro", flat=True).first())
            self.hash_anterior = ultimo or HASH_INICIAL
            self.hash_registro = calcular_hash(self.hash_anterior, self.dados_para_hash())
            super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise PermissionDenied("Registros encadeados não podem ser apagados.")

    def integro(self):
        return self.hash_registro == calcular_hash(self.hash_anterior, self.dados_para_hash())


# ---------------------------------------------------------------------------
class Caso(models.Model):
    class Tipo(models.TextChoices):
        INQUERITO = "IP", "Inquérito policial"
        RIF = "RIF", "Relatório de Inteligência"
        ORDEM_MISSAO = "OM", "Ordem de missão"
        OUTRO = "OUTRO", "Outro procedimento"

    numero_procedimento = models.CharField("nº do procedimento", max_length=80, unique=True)
    tipo = models.CharField(max_length=10, choices=Tipo.choices, default=Tipo.RIF)
    unidade = models.CharField(max_length=120)
    descricao = models.TextField("descrição/objeto", blank=True)
    responsavel = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                                    related_name="casos")
    decisao_numero = models.CharField("nº da decisão judicial", max_length=80, blank=True)
    decisao_vara = models.CharField("juízo/vara", max_length=160, blank=True)
    decisao_validade = models.DateField("decisão válida até", null=True, blank=True)
    decisao_arquivo = models.FileField("cópia da decisão (PDF)", upload_to="decisoes/",
                                       null=True, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-criado_em"]
        permissions = [("ver_todos_casos", "Pode ver casos de todos os agentes")]

    def __str__(self):
        return f"{self.get_tipo_display()} {self.numero_procedimento}"

    def autorizacao_vigente(self):
        """True se houver decisão judicial registrada e dentro da validade."""
        if not self.decisao_numero:
            return False
        if self.decisao_validade and self.decisao_validade < timezone.localdate():
            return False
        return True

    autorizacao_vigente.boolean = True
    autorizacao_vigente.short_description = "decisão vigente"


class Link(models.Model):
    class Status(models.TextChoices):
        PENDENTE = "PENDENTE", "Pendente de aprovação"
        ATIVO = "ATIVO", "Ativo"
        REJEITADO = "REJEITADO", "Rejeitado"
        ENCERRADO = "ENCERRADO", "Encerrado"

    token = models.CharField(max_length=32, unique=True, default=gerar_token, editable=False)
    caso = models.ForeignKey(Caso, on_delete=models.PROTECT, related_name="links")
    destino = models.URLField("URL de destino (para onde a pessoa é redirecionada)")
    finalidade = models.TextField("finalidade/justificativa")
    validade = models.DateTimeField("link válido até")
    status = models.CharField(max_length=10, choices=Status.choices,
                              default=Status.PENDENTE, editable=False)
    criado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                                   related_name="links_criados", editable=False)
    aprovado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                                     related_name="links_aprovados", null=True,
                                     blank=True, editable=False)
    aprovado_em = models.DateTimeField(null=True, blank=True, editable=False)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-criado_em"]
        permissions = [
            ("aprovar_link", "Pode aprovar, rejeitar e encerrar links"),
            ("gerar_relatorio", "Pode gerar relatório PDF"),
        ]

    def __str__(self):
        return f"{self.token} ({self.caso.numero_procedimento})"

    @property
    def url_captura(self):
        return f"{settings.URL_BASE_CAPTURA}/r/{self.token}"

    def pode_capturar(self):
        if self.status != self.Status.ATIVO:
            return False
        if self.validade and self.validade < timezone.now():
            return False
        if settings.EXIGIR_DECISAO_JUDICIAL and not self.caso.autorizacao_vigente():
            return False
        return True


class Captura(RegistroEncadeado):
    link = models.ForeignKey(Link, on_delete=models.PROTECT, related_name="capturas")
    data_hora_utc = models.DateTimeField(default=timezone.now)
    ip = models.GenericIPAddressField()
    porta_origem = models.PositiveIntegerField(null=True, blank=True)
    metodo = models.CharField(max_length=10)
    caminho = models.CharField(max_length=500)
    user_agent = models.TextField(blank=True)
    cabecalhos = models.JSONField(default=dict)
    geo = models.JSONField(default=dict)
    provavel_robo = models.BooleanField("provável pré-visualização/robô", default=False)

    class Meta:
        ordering = ["-data_hora_utc"]

    def __str__(self):
        return f"{self.ip}:{self.porta_origem or '?'} em {self.data_hora_utc:%d/%m/%Y %H:%M:%S} UTC"

    def dados_para_hash(self):
        return {
            "link": self.link.token,
            "data_hora_utc": self.data_hora_utc.isoformat(),
            "ip": self.ip,
            "porta_origem": self.porta_origem,
            "metodo": self.metodo,
            "caminho": self.caminho,
            "user_agent": self.user_agent,
            "cabecalhos": self.cabecalhos,
            "geo": self.geo,
            "provavel_robo": self.provavel_robo,
        }


class ConsultaProvedor(RegistroEncadeado):
    """Resultado da consulta RDAP (titular do bloco IP) — também imutável e encadeado."""
    captura = models.ForeignKey(Captura, on_delete=models.PROTECT,
                                related_name="consultas_provedor")
    data_hora_utc = models.DateTimeField(default=timezone.now)
    sucesso = models.BooleanField(default=False)
    erro = models.TextField(blank=True)
    fonte_url = models.CharField("fonte", max_length=500, blank=True)
    bloco = models.CharField("bloco IP", max_length=100, blank=True)
    nome_rede = models.CharField(max_length=200, blank=True)
    pais = models.CharField(max_length=10, blank=True)
    asn = models.CharField("ASN", max_length=100, blank=True)
    titular_nome = models.CharField("titular (razão social)", max_length=300, blank=True)
    titular_documento = models.CharField("CNPJ/documento", max_length=50, blank=True)
    titular_handle = models.CharField("identificador do titular", max_length=100, blank=True)
    representante_legal = models.CharField(max_length=200, blank=True)
    endereco = models.CharField(max_length=500, blank=True)
    email_abuso = models.CharField("e-mail de abuso/contato", max_length=500, blank=True)
    registro_em = models.CharField("bloco registrado em", max_length=40, blank=True)
    alterado_em = models.CharField("última alteração", max_length=40, blank=True)
    resposta_bruta = models.JSONField(default=dict)
    hash_resposta = models.CharField("SHA-256 da resposta original", max_length=64, blank=True)

    class Meta:
        ordering = ["-data_hora_utc"]
        verbose_name = "consulta de provedor (RDAP)"
        verbose_name_plural = "consultas de provedor (RDAP)"

    def __str__(self):
        return f"{self.captura.ip} → {self.titular_nome or self.erro[:60]}"

    def dados_para_hash(self):
        return {
            "captura": self.captura.hash_registro,
            "data_hora_utc": self.data_hora_utc.isoformat(),
            "sucesso": self.sucesso,
            "erro": self.erro,
            "fonte_url": self.fonte_url,
            "hash_resposta": self.hash_resposta,
            "bloco": self.bloco,
            "nome_rede": self.nome_rede,
            "pais": self.pais,
            "asn": self.asn,
            "titular_nome": self.titular_nome,
            "titular_documento": self.titular_documento,
            "titular_handle": self.titular_handle,
            "representante_legal": self.representante_legal,
            "endereco": self.endereco,
            "email_abuso": self.email_abuso,
            "registro_em": self.registro_em,
            "alterado_em": self.alterado_em,
            "resposta_bruta": self.resposta_bruta,
        }


class Auditoria(RegistroEncadeado):
    data_hora_utc = models.DateTimeField(default=timezone.now)
    usuario = models.CharField(max_length=150, blank=True)
    acao = models.CharField(max_length=60)
    objeto = models.CharField(max_length=200, blank=True)
    detalhes = models.JSONField(default=dict)
    ip_agente = models.CharField(max_length=64, blank=True)

    class Meta:
        ordering = ["-data_hora_utc"]
        verbose_name_plural = "auditoria"

    def __str__(self):
        return f"{self.data_hora_utc:%d/%m/%Y %H:%M:%S} {self.usuario} {self.acao}"

    def dados_para_hash(self):
        return {
            "data_hora_utc": self.data_hora_utc.isoformat(),
            "usuario": self.usuario,
            "acao": self.acao,
            "objeto": self.objeto,
            "detalhes": self.detalhes,
            "ip_agente": self.ip_agente,
        }
