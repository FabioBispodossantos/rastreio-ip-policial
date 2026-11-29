from django.conf import settings
from django.contrib import admin, messages
from django.urls import reverse
from django.utils import timezone
from django.utils.html import format_html

from .auditoria import registrar
from .models import Auditoria, Captura, Caso, ConsultaProvedor, Link
from .provedor import enriquecer


def ve_tudo(user):
    return user.is_superuser or user.has_perm("core.ver_todos_casos")


class AuditadoAdmin(admin.ModelAdmin):
    """Registra na auditoria toda criação/alteração e consulta de detalhe."""

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        registrar("alterou" if change else "criou", objeto=f"{obj._meta.verbose_name} {obj.pk}",
                  request=request,
                  detalhes={"campos": form.changed_data} if change else {"repr": str(obj)})

    def change_view(self, request, object_id, form_url="", extra_context=None):
        if request.method == "GET":
            registrar("consultou", objeto=f"{self.model._meta.verbose_name} {object_id}",
                      request=request)
        return super().change_view(request, object_id, form_url, extra_context)

    def has_delete_permission(self, request, obj=None):
        return False  # preservação: encerre em vez de apagar

    def get_actions(self, request):
        acoes = super().get_actions(request)
        acoes.pop("delete_selected", None)
        return acoes


# ---------------------------------------------------------------------------
@admin.register(Caso)
class CasoAdmin(AuditadoAdmin):
    list_display = ("numero_procedimento", "tipo", "unidade", "responsavel",
                    "decisao_numero", "decisao_validade", "autorizacao_vigente", "criado_em")
    list_filter = ("tipo", "unidade")
    search_fields = ("numero_procedimento", "descricao", "decisao_numero")
    readonly_fields = ("criado_em",)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs if ve_tudo(request.user) else qs.filter(responsavel=request.user)

    def get_exclude(self, request, obj=None):
        return () if ve_tudo(request.user) else ("responsavel",)

    def save_model(self, request, obj, form, change):
        if not change and not obj.responsavel_id:
            obj.responsavel = request.user
        super().save_model(request, obj, form, change)


# ---------------------------------------------------------------------------
@admin.register(Link)
class LinkAdmin(AuditadoAdmin):
    list_display = ("token", "caso", "status", "validade", "criado_por", "aprovado_por",
                    "qtd_capturas", "endereco", "relatorio")
    list_filter = ("status",)
    search_fields = ("token", "caso__numero_procedimento", "finalidade")
    readonly_fields = ("token", "endereco", "status", "criado_por", "aprovado_por",
                       "aprovado_em", "criado_em")
    actions = ["aprovar", "rejeitar", "encerrar"]

    def get_queryset(self, request):
        qs = super().get_queryset(request).select_related("caso", "criado_por", "aprovado_por")
        return qs if ve_tudo(request.user) else qs.filter(caso__responsavel=request.user)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "caso" and not ve_tudo(request.user):
            kwargs["queryset"] = Caso.objects.filter(responsavel=request.user)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def get_readonly_fields(self, request, obj=None):
        campos = list(self.readonly_fields)
        if obj and obj.status != Link.Status.PENDENTE:
            campos += ["caso", "destino", "finalidade", "validade"]  # trava após aprovação
        return campos

    def save_model(self, request, obj, form, change):
        if not change:
            obj.criado_por = request.user
        super().save_model(request, obj, form, change)

    @admin.display(description="capturas")
    def qtd_capturas(self, obj):
        return obj.capturas.count()

    @admin.display(description="endereço de captura")
    def endereco(self, obj):
        return obj.url_captura if obj.pk else "-"

    @admin.display(description="relatório")
    def relatorio(self, obj):
        return format_html('<a href="{}">PDF</a>', reverse("relatorio_pdf", args=[obj.pk]))

    # ---- ações de chefia --------------------------------------------------
    def _pode_aprovar(self, request):
        return request.user.has_perm("core.aprovar_link")

    @admin.action(description="Aprovar e ativar links selecionados")
    def aprovar(self, request, queryset):
        if not self._pode_aprovar(request):
            self.message_user(request, "Sem permissão para aprovar.", messages.ERROR)
            return
        for link in queryset.select_related("caso"):
            if link.status != Link.Status.PENDENTE:
                self.message_user(request, f"{link.token}: não está pendente.", messages.WARNING)
                continue
            if link.criado_por_id == request.user.id:
                self.message_user(request, f"{link.token}: quem criou não pode aprovar o próprio link.",
                                  messages.ERROR)
                continue
            if settings.EXIGIR_DECISAO_JUDICIAL and not link.caso.autorizacao_vigente():
                self.message_user(request, f"{link.token}: o caso não tem decisão judicial vigente.",
                                  messages.ERROR)
                continue
            link.status = Link.Status.ATIVO
            link.aprovado_por = request.user
            link.aprovado_em = timezone.now()
            link.save(update_fields=["status", "aprovado_por", "aprovado_em"])
            registrar("aprovou_link", objeto=f"Link {link.pk}", request=request,
                      detalhes={"token": link.token, "caso": link.caso.numero_procedimento})
            self.message_user(request, f"{link.token}: ativado. Endereço: {link.url_captura}")

    def _mudar(self, request, queryset, novo, acao):
        if not self._pode_aprovar(request):
            self.message_user(request, "Sem permissão.", messages.ERROR)
            return
        for link in queryset:
            link.status = novo
            link.save(update_fields=["status"])
            registrar(acao, objeto=f"Link {link.pk}", request=request, detalhes={"token": link.token})
        self.message_user(request, f"{queryset.count()} link(s) atualizados.")

    @admin.action(description="Rejeitar links selecionados")
    def rejeitar(self, request, queryset):
        self._mudar(request, queryset.filter(status=Link.Status.PENDENTE),
                    Link.Status.REJEITADO, "rejeitou_link")

    @admin.action(description="Encerrar links selecionados (param de capturar)")
    def encerrar(self, request, queryset):
        self._mudar(request, queryset.exclude(status=Link.Status.ENCERRADO),
                    Link.Status.ENCERRADO, "encerrou_link")


# ---------------------------------------------------------------------------
class SomenteLeituraAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class ConsultaProvedorInline(admin.StackedInline):
    model = ConsultaProvedor
    extra = 0
    can_delete = False
    fields = ("data_hora_utc", "sucesso", "titular_nome", "titular_documento", "bloco", "asn",
              "email_abuso", "representante_legal", "endereco", "fonte_url", "hash_resposta", "erro")
    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(Captura)
class CapturaAdmin(SomenteLeituraAdmin):
    list_display = ("data_hora_utc", "ip", "porta_origem", "cidade", "provedor", "titular",
                    "provavel_robo", "link", "integridade")
    inlines = [ConsultaProvedorInline]
    actions = ["consultar_provedor"]

    @admin.action(description="Consultar titular do IP (RDAP / registro.br)")
    def consultar_provedor(self, request, queryset):
        if not settings.CONSULTA_RDAP_ATIVA:
            self.message_user(request, "Consulta RDAP desativada (CONSULTA_RDAP_ATIVA=False).",
                              messages.WARNING)
            return
        ok = falha = 0
        for cap in queryset[:50]:
            c = enriquecer(cap, usuario=request.user, request=request)
            if c and c.sucesso:
                ok += 1
            else:
                falha += 1
                if c:
                    self.message_user(request, f"{cap.ip}: {c.erro[:200]}", messages.WARNING)
        self.message_user(request, f"Consultas concluídas: {ok} com sucesso, {falha} com falha "
                                   f"(máx. 50 por vez).")

    @admin.display(description="titular (RDAP)")
    def titular(self, obj):
        c = obj.consultas_provedor.filter(sucesso=True).order_by("-id").first()
        if not c:
            return "-"
        return f"{c.titular_nome} ({c.titular_documento})" if c.titular_documento else c.titular_nome
    list_filter = ("provavel_robo", "link__caso")
    search_fields = ("ip", "user_agent", "link__token", "link__caso__numero_procedimento")
    readonly_fields = [f.name for f in Captura._meta.fields]

    def get_queryset(self, request):
        qs = super().get_queryset(request).select_related("link__caso")
        return qs if ve_tudo(request.user) else qs.filter(link__caso__responsavel=request.user)

    def change_view(self, request, object_id, form_url="", extra_context=None):
        registrar("consultou", objeto=f"captura {object_id}", request=request)
        return super().change_view(request, object_id, form_url, extra_context)

    @admin.display(description="cidade")
    def cidade(self, obj):
        g = obj.geo or {}
        return ", ".join(x for x in [g.get("cidade"), g.get("estado")] if x) or "-"

    @admin.display(description="provedor")
    def provedor(self, obj):
        return (obj.geo or {}).get("provedor", "-")

    @admin.display(description="íntegro", boolean=True)
    def integridade(self, obj):
        return obj.integro()


@admin.register(Auditoria)
class AuditoriaAdmin(SomenteLeituraAdmin):
    list_display = ("data_hora_utc", "usuario", "acao", "objeto", "ip_agente", "integridade")
    list_filter = ("acao", "usuario")
    search_fields = ("usuario", "acao", "objeto")
    readonly_fields = [f.name for f in Auditoria._meta.fields]

    @admin.display(description="íntegro", boolean=True)
    def integridade(self, obj):
        return obj.integro()


@admin.register(ConsultaProvedor)
class ConsultaProvedorAdmin(SomenteLeituraAdmin):
    list_display = ("data_hora_utc", "ip", "sucesso", "titular_nome", "titular_documento",
                    "bloco", "asn", "email_abuso", "integridade")
    list_filter = ("sucesso",)
    search_fields = ("captura__ip", "titular_nome", "titular_documento", "bloco")
    readonly_fields = [f.name for f in ConsultaProvedor._meta.fields]

    def get_queryset(self, request):
        qs = super().get_queryset(request).select_related("captura__link__caso")
        return qs if ve_tudo(request.user) else qs.filter(
            captura__link__caso__responsavel=request.user)

    @admin.display(description="IP")
    def ip(self, obj):
        return obj.captura.ip

    @admin.display(description="íntegro", boolean=True)
    def integridade(self, obj):
        return obj.integro()
