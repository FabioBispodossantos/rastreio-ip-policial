"""
Identificação do titular do bloco IP (provedor) via RDAP.

RDAP (RFC 9082/9083) é o sucessor padronizado do WHOIS, com resposta em JSON.
- IPs brasileiros: consulta direta ao NIC.br (rdap.registro.br), que é o
  registro nacional e informa razão social, CNPJ e contato de abuso.
- Demais IPs: rdap.org, que redireciona ao registro regional competente
  (LACNIC, ARIN, RIPE, APNIC, AFRINIC).

Atenção: esta consulta envia o IP a um registro público da internet.
Desative com CONSULTA_RDAP_ATIVA=False se a operação exigir sigilo absoluto.
"""
import hashlib
import ipaddress
import json
import urllib.error
import urllib.request
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

USER_AGENT = "RastreioIP/1.0 (consulta institucional RDAP)"


# ---------------------------------------------------------------------------
# Rede
# ---------------------------------------------------------------------------
def _baixar(url, timeout):
    req = urllib.request.Request(url, headers={
        "Accept": "application/rdap+json, application/json",
        "User-Agent": USER_AGENT,
    })
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # segue redirecionamentos
        return resp.geturl(), resp.read()


def consultar_rdap(ip, pais_iso=None):
    """Retorna dict com dados extraídos + resposta bruta + hash. Lança RuntimeError se falhar."""
    obj = ipaddress.ip_address(ip)
    if not obj.is_global:
        raise RuntimeError("IP privado/reservado — não há titular público a consultar")

    fontes = []
    if pais_iso in (None, "", "BR"):
        fontes.append(settings.RDAP_REGISTRO_BR + ip)
    fontes.append(settings.RDAP_GENERICO + ip)

    erros = []
    for url in fontes:
        try:
            final, corpo = _baixar(url, settings.RDAP_TIMEOUT)
            dados = json.loads(corpo)
            if dados.get("objectClassName") != "ip network":
                erros.append(f"{url}: resposta não é um bloco IP")
                continue
            resultado = extrair(dados)
            resultado.update({
                "fonte_url": final,
                "resposta_bruta": dados,
                "hash_resposta": hashlib.sha256(corpo).hexdigest(),
            })
            return resultado
        except urllib.error.HTTPError as e:
            erros.append(f"{url}: HTTP {e.code}")
        except Exception as e:  # timeout, DNS, JSON inválido...
            erros.append(f"{url}: {e.__class__.__name__}: {e}")
    raise RuntimeError(" | ".join(erros))


# ---------------------------------------------------------------------------
# Interpretação da resposta RDAP
# ---------------------------------------------------------------------------
def _vcard(entidade):
    out = {"emails": [], "telefones": []}
    try:
        itens = entidade.get("vcardArray", [None, []])[1]
    except (IndexError, TypeError):
        return out
    for item in itens:
        if len(item) < 4:
            continue
        nome, params, _tipo, valor = item[0], item[1], item[2], item[3]
        if nome == "fn":
            out["nome"] = valor
        elif nome == "email":
            out["emails"].append(valor)
        elif nome == "tel":
            out["telefones"].append(str(valor).replace("tel:", ""))
        elif nome == "adr":
            if isinstance(params, dict) and params.get("label"):
                out["endereco"] = params["label"].replace("\n", ", ")
            elif isinstance(valor, list):
                partes = []
                for v in valor:
                    partes += v if isinstance(v, list) else [v]
                out["endereco"] = ", ".join(str(p) for p in partes if p)
    return out


def _percorrer(entidades):
    for e in entidades or []:
        yield e
        yield from _percorrer(e.get("entities"))


def _documento(entidade):
    ids = {}
    for p in entidade.get("publicIds") or []:
        ids[str(p.get("type", "")).lower()] = p.get("identifier")
    return ids.get("cnpj") or ids.get("cpf") or next(iter(ids.values()), None)


def _bloco(d):
    cidrs = d.get("cidr0_cidrs") or []
    if cidrs:
        c = cidrs[0]
        prefixo = c.get("v4prefix") or c.get("v6prefix")
        if prefixo:
            return f"{prefixo}/{c.get('length')}"
    if d.get("startAddress") and d.get("endAddress"):
        return f"{d['startAddress']} – {d['endAddress']}"
    return d.get("handle", "")


def _asn(d):
    for chave in ("nicbr_autnum", "autnum"):
        if d.get(chave):
            return str(d[chave])
    origem = d.get("arin_originas0_originautnums")
    if origem:
        return ", ".join(str(x) for x in origem)
    return ""


def extrair(d):
    titular = None
    abuso, contatos = [], []
    for e in _percorrer(d.get("entities")):
        papeis = e.get("roles") or []
        vc = _vcard(e)
        if "registrant" in papeis and titular is None:
            titular = {
                "nome": vc.get("nome", ""),
                "documento": _documento(e) or "",
                "handle": e.get("handle", ""),
                "representante": e.get("legalRepresentative", ""),
                "endereco": vc.get("endereco", ""),
            }
        if "abuse" in papeis:
            abuso += vc["emails"]
        contatos.append({"handle": e.get("handle"), "papeis": papeis,
                         "nome": vc.get("nome"), "emails": vc["emails"],
                         "telefones": vc["telefones"]})
    if titular is None:
        primeiro = next((c for c in contatos if c.get("nome")), None)
        titular = {"nome": (primeiro or {}).get("nome", "") or d.get("name", ""),
                   "documento": "", "handle": (primeiro or {}).get("handle", ""),
                   "representante": "", "endereco": ""}
    if not abuso:  # alguns registros não marcam o papel "abuse"
        for c in contatos:
            if "technical" in c["papeis"] or "administrative" in c["papeis"]:
                abuso += c["emails"]
    eventos = {ev.get("eventAction"): ev.get("eventDate") for ev in d.get("events") or []}
    return {
        "bloco": _bloco(d),
        "nome_rede": d.get("name", "") or "",
        "pais": d.get("country", "") or "",
        "asn": _asn(d),
        "titular_nome": titular["nome"] or "",
        "titular_documento": titular["documento"] or "",
        "titular_handle": titular["handle"] or "",
        "representante_legal": titular["representante"] or "",
        "endereco": titular["endereco"] or "",
        "email_abuso": ", ".join(dict.fromkeys(abuso)),
        "contatos": contatos,
        "registro_em": eventos.get("registration", "") or "",
        "alterado_em": eventos.get("last changed", "") or "",
    }


# ---------------------------------------------------------------------------
# Integração com o banco
# ---------------------------------------------------------------------------
CAMPOS = ["bloco", "nome_rede", "pais", "asn", "titular_nome", "titular_documento",
          "titular_handle", "representante_legal", "endereco", "email_abuso",
          "registro_em", "alterado_em"]


def enriquecer(captura, usuario=None, request=None, forcar=False):
    """
    Cria um registro ConsultaProvedor para a captura.
    Reaproveita consulta bem-sucedida do mesmo IP feita há menos de RDAP_CACHE_DIAS.
    """
    from .auditoria import registrar
    from .models import ConsultaProvedor

    if not settings.CONSULTA_RDAP_ATIVA:
        return None
    if not forcar:
        existente = captura.consultas_provedor.filter(sucesso=True).order_by("-id").first()
        if existente:
            return existente
        limite = timezone.now() - timedelta(days=settings.RDAP_CACHE_DIAS)
        anterior = (ConsultaProvedor.objects.filter(captura__ip=captura.ip, sucesso=True,
                                                    data_hora_utc__gte=limite)
                    .order_by("-id").first())
        if anterior:
            c = ConsultaProvedor.objects.create(
                captura=captura, sucesso=True,
                fonte_url=f"reaproveitada da consulta nº {anterior.pk} ({anterior.fonte_url})",
                hash_resposta=anterior.hash_resposta, resposta_bruta=anterior.resposta_bruta,
                **{k: getattr(anterior, k) for k in CAMPOS})
            return c

    try:
        r = consultar_rdap(captura.ip, (captura.geo or {}).get("pais_iso"))
        c = ConsultaProvedor.objects.create(
            captura=captura, sucesso=True, fonte_url=r["fonte_url"],
            hash_resposta=r["hash_resposta"], resposta_bruta=r["resposta_bruta"],
            **{k: (r.get(k) or "")[:500] for k in CAMPOS})
    except RuntimeError as e:
        c = ConsultaProvedor.objects.create(captura=captura, sucesso=False, erro=str(e)[:2000])
    registrar("consultou_rdap", usuario=usuario, request=request,
              objeto=f"captura {captura.pk}",
              detalhes={"ip": captura.ip, "sucesso": c.sucesso, "titular": c.titular_nome,
                        "fonte": c.fonte_url, "hash_resposta": c.hash_resposta})
    return c
