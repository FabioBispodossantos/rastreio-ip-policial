import hashlib
from io import BytesIO
from zoneinfo import ZoneInfo

from django.conf import settings
from django.contrib.auth.decorators import login_required, permission_required
from django.http import Http404, HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.cache import never_cache

from .auditoria import registrar
from .models import Captura, Link
from .provedor import enriquecer
from .utils import (calcular_hash, extrair_cabecalhos, extrair_ip_porta,
                    geolocalizar, provavel_robo, HASH_INICIAL)

BRASILIA = ZoneInfo("America/Sao_Paulo")


# ---------------------------------------------------------------------------
# Endpoint público de captura
# ---------------------------------------------------------------------------
@never_cache
def capturar(request, token):
    """
    Registra a conexão e redireciona para o destino.
    Link inexistente, pendente, vencido ou sem decisão vigente -> 404 genérico,
    sem gravar nada (não há autorização para capturar).
    """
    link = Link.objects.select_related("caso").filter(token=token).first()
    if link is None or not link.pode_capturar():
        raise Http404()

    ip, porta = extrair_ip_porta(request)
    ua = request.META.get("HTTP_USER_AGENT", "")[:2000]
    Captura.objects.create(
        link=link,
        ip=ip,
        porta_origem=porta,
        metodo=request.method[:10],
        caminho=request.get_full_path()[:500],
        user_agent=ua,
        cabecalhos=extrair_cabecalhos(request),
        geo=geolocalizar(ip),
        provavel_robo=provavel_robo(ua, request.method),
    )
    resposta = HttpResponseRedirect(link.destino)
    resposta["Referrer-Policy"] = "no-referrer"
    return resposta


# ---------------------------------------------------------------------------
# Relatório PDF
# ---------------------------------------------------------------------------
def _fmt(dt):
    utc = dt.astimezone(ZoneInfo("UTC"))
    local = dt.astimezone(BRASILIA)
    return (utc.strftime("%d/%m/%Y %H:%M:%S UTC"),
            local.strftime("%d/%m/%Y %H:%M:%S (UTC%z) Brasília"))


@login_required
@permission_required("core.gerar_relatorio", raise_exception=True)
def relatorio_pdf(request, pk):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import (Paragraph, SimpleDocTemplate, Spacer, Table,
                                    TableStyle)

    if settings.EXIGIR_2FA and not request.user.is_verified():
        raise Http404()

    link = get_object_or_404(Link.objects.select_related("caso", "criado_por", "aprovado_por"),
                             pk=pk)
    caso = link.caso
    if not (request.user.has_perm("core.ver_todos_casos") or caso.responsavel_id == request.user.id):
        raise Http404()

    capturas = list(link.capturas.order_by("id"))
    # Consulta o titular (RDAP) das capturas humanas ainda sem consulta
    if settings.CONSULTA_RDAP_ATIVA and settings.RDAP_NO_RELATORIO:
        for c in capturas:
            if not c.provavel_robo:
                enriquecer(c, usuario=request.user, request=request)
    titulares = {}
    for c in capturas:
        cp = c.consultas_provedor.filter(sucesso=True).order_by("-id").first()
        if cp:
            titulares[c.pk] = cp
    integras = all(c.integro() for c in capturas)
    hash_conjunto = calcular_hash(HASH_INICIAL, [c.hash_registro for c in capturas])

    estilos = getSampleStyleSheet()
    pequeno = estilos["BodyText"].clone("pequeno", fontSize=7, leading=8.5)
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), leftMargin=1.5 * cm,
                            rightMargin=1.5 * cm, topMargin=1.5 * cm, bottomMargin=1.5 * cm,
                            title=f"Relatório de capturas — {caso.numero_procedimento}")
    gerado_utc, gerado_local = _fmt(timezone.now())
    el = [
        Paragraph("RELATÓRIO DE CAPTURA DE CONEXÕES — USO RESTRITO", estilos["Title"]),
        Paragraph(f"<b>Procedimento:</b> {caso}  |  <b>Unidade:</b> {caso.unidade}  |  "
                  f"<b>Responsável:</b> {caso.responsavel.get_full_name() or caso.responsavel}",
                  estilos["BodyText"]),
        Paragraph(f"<b>Decisão judicial:</b> {caso.decisao_numero or 'não registrada'} — "
                  f"{caso.decisao_vara or '-'} — válida até "
                  f"{caso.decisao_validade.strftime('%d/%m/%Y') if caso.decisao_validade else '-'}",
                  estilos["BodyText"]),
        Paragraph(f"<b>Link:</b> {link.url_captura}  |  <b>Destino:</b> {link.destino}",
                  estilos["BodyText"]),
        Paragraph(f"<b>Criado por:</b> {link.criado_por}  |  <b>Aprovado por:</b> "
                  f"{link.aprovado_por or '-'} em "
                  f"{_fmt(link.aprovado_em)[1] if link.aprovado_em else '-'}  |  "
                  f"<b>Status:</b> {link.get_status_display()}", estilos["BodyText"]),
        Paragraph(f"<b>Finalidade:</b> {link.finalidade}", estilos["BodyText"]),
        Spacer(1, 0.4 * cm),
    ]

    dados = [["#", "Data/hora", "IP", "Porta", "Geolocalização / Provedor",
              "User-Agent", "Robô?", "Hash (SHA-256)"]]
    for i, c in enumerate(capturas, 1):
        utc, local = _fmt(c.data_hora_utc)
        g = c.geo or {}
        geo_txt = ", ".join(str(x) for x in [g.get("cidade"), g.get("estado"),
                                             g.get("pais_iso")] if x) or g.get("observacao", "-")
        if g.get("provedor"):
            geo_txt += f" — AS{g.get('asn')} {g.get('provedor')}"
        if c.pk in titulares:
            t = titulares[c.pk]
            geo_txt += f"<br/><b>Titular:</b> {t.titular_nome} {t.titular_documento} ({t.bloco})"
        dados.append([
            str(i), Paragraph(f"{utc}<br/>{local}", pequeno), c.ip,
            str(c.porta_origem or "n/i"), Paragraph(geo_txt, pequeno),
            Paragraph(c.user_agent[:220] or "-", pequeno), "SIM" if c.provavel_robo else "não",
            Paragraph(c.hash_registro, pequeno),
        ])
    tabela = Table(dados, repeatRows=1, colWidths=[0.8 * cm, 4.2 * cm, 3 * cm, 1.6 * cm,
                                                   4.5 * cm, 6.5 * cm, 1.2 * cm, 4.8 * cm])
    tabela.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2d3d")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    el.append(tabela if capturas else Paragraph("Nenhuma captura registrada.", estilos["BodyText"]))

    # Bloco pronto para requisição ao provedor (só acessos não-robô)
    humanos = [c for c in capturas if not c.provavel_robo]
    el += [Spacer(1, 0.4 * cm),
           Paragraph("DADOS PARA REQUISIÇÃO AO PROVEDOR DE CONEXÃO (Lei 12.965/2014, arts. 10, 13 e 22)",
                     estilos["Heading3"])]
    if humanos:
        for c in humanos:
            utc, local = _fmt(c.data_hora_utc)
            t = titulares.get(c.pk)
            if t:
                provedor = (f"<b>{t.titular_nome}</b>"
                            + (f", CNPJ/doc. <b>{t.titular_documento}</b>" if t.titular_documento else "")
                            + (f", bloco {t.bloco}" if t.bloco else "")
                            + (f", ASN {t.asn}" if t.asn else "")
                            + (f", contato {t.email_abuso}" if t.email_abuso else "")
                            + f". Fonte: {t.fonte_url} (SHA-256 da resposta: {t.hash_resposta})")
            else:
                provedor = ((c.geo or {}).get("provedor") or "não identificado") + \
                           " — consulta RDAP indisponível; verificar em registro.br"
            el.append(Paragraph(
                f"IP <b>{c.ip}</b>, porta lógica de origem <b>{c.porta_origem or 'NÃO CAPTURADA'}</b>, "
                f"em <b>{utc}</b> ({local}).<br/>Provedor/titular do bloco: {provedor}",
                estilos["BodyText"]))
            el.append(Spacer(1, 0.15 * cm))
    else:
        el.append(Paragraph("Não há acessos classificados como humanos.", estilos["BodyText"]))

    el += [Spacer(1, 0.4 * cm),
           Paragraph(f"<b>Integridade da cadeia de capturas:</b> "
                     f"{'ÍNTEGRA' if integras else 'FALHA — REGISTRO ADULTERADO'}", estilos["BodyText"]),
           Paragraph(f"<b>Hash do conjunto de capturas:</b> {hash_conjunto}", pequeno),
           Paragraph(f"Gerado por {request.user} em {gerado_utc} / {gerado_local}. "
                     f"O hash SHA-256 deste arquivo PDF fica registrado na trilha de auditoria.",
                     pequeno)]
    doc.build(el)
    pdf = buf.getvalue()
    hash_pdf = hashlib.sha256(pdf).hexdigest()
    registrar("gerou_relatorio", objeto=f"Link {link.pk}", request=request,
              detalhes={"caso": caso.numero_procedimento, "capturas": len(capturas),
                        "hash_pdf": hash_pdf, "hash_conjunto": hash_conjunto,
                        "cadeia_integra": integras,
                        "consultas_rdap": [t.pk for t in titulares.values()]})

    resposta = HttpResponse(pdf, content_type="application/pdf")
    resposta["Content-Disposition"] = (
        f'attachment; filename="relatorio_{caso.numero_procedimento.replace("/", "-")}_link{link.pk}.pdf"')
    resposta["X-Hash-SHA256"] = hash_pdf
    return resposta


# ---------------------------------------------------------------------------
# Autocadastro (solicitação de conta — nasce inativa, aguardando aprovação)
# ---------------------------------------------------------------------------
def registrar_conta(request):
    from django.core.mail import mail_admins
    from django.shortcuts import render

    from .forms import RegistroForm

    if not settings.PERMITIR_AUTOCADASTRO:
        raise Http404()

    if request.method == "POST":
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            from .auditoria import registrar as auditar
            auditar("solicitou_conta", usuario=user, request=request,
                    detalhes={"email": user.email, "nome": user.first_name,
                              "matricula": form.cleaned_data.get("matricula", "")})
            try:
                mail_admins(
                    "Nova solicitação de conta — Sistema de Captura de IP",
                    f"Usuário '{user.username}' ({user.first_name}, {user.email}, "
                    f"matrícula {form.cleaned_data.get('matricula','')}) solicitou acesso.\n\n"
                    f"A conta está INATIVA. Para liberar: painel > Usuários > marque "
                    f"'Ativo' e 'Membro da equipe' e adicione ao grupo (Agente/Chefe/Auditor).",
                    fail_silently=True)
            except Exception:
                pass
            return render(request, "registration/registrar_ok.html")
    else:
        form = RegistroForm()
    return render(request, "registration/registrar.html", {"form": form})
