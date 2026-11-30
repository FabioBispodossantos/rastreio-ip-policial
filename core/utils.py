"""Funções auxiliares: hash, extração de IP/porta, detecção de robôs e GeoIP offline."""
import hashlib
import ipaddress
import json
from functools import lru_cache

from django.conf import settings

HASH_INICIAL = "0" * 64

# Agentes que abrem links sozinhos para gerar pré-visualização
ASSINATURAS_ROBO = [
    "whatsapp", "telegrambot", "facebookexternalhit", "facebot", "twitterbot",
    "slackbot", "discordbot", "linkedinbot", "skypeuripreview", "googlebot",
    "bingbot", "applebot", "yandex", "pinterest", "embedly", "vkshare",
    "microsoftpreview", "outlook", "curl", "wget", "python-requests", "go-http-client",
    "headlesschrome", "bot", "crawler", "spider", "preview",
]

CABECALHOS_IGNORADOS = {"HTTP_COOKIE", "HTTP_AUTHORIZATION"}


def canonico(dados):
    return json.dumps(dados, sort_keys=True, ensure_ascii=False, default=str,
                      separators=(",", ":"))


def calcular_hash(hash_anterior, dados):
    return hashlib.sha256((hash_anterior + canonico(dados)).encode("utf-8")).hexdigest()


def _normalizar_ip(valor):
    try:
        ip = ipaddress.ip_address(valor.strip())
        if ip.version == 6 and ip.ipv4_mapped:
            ip = ip.ipv4_mapped
        return str(ip)
    except (ValueError, AttributeError):
        return None


def _porta(valor):
    try:
        p = int(valor)
        return p if 0 < p < 65536 else None
    except (TypeError, ValueError):
        return None


def extrair_ip_porta(request):
    """
    IP e porta de origem do visitante.
    Só confia em cabeçalhos encaminhados quando a conexão vem de um proxy
    listado em PROXIES_CONFIAVEIS (evita falsificação por cabeçalho).

    Ordem dos cabeçalhos aceitos (do proxy confiável):
      1. X-Real-IP / X-Real-Port  — repassados pelo Nginx (produção, inclui a porta)
      2. CF-Connecting-IP         — túnel Cloudflare (cloudflared)
      3. X-Forwarded-For (1º hop) — demais proxies/túneis
    """
    meta = request.META
    remoto = _normalizar_ip(meta.get("REMOTE_ADDR", "")) or "0.0.0.0"
    porta = meta.get("REMOTE_PORT")
    if remoto in settings.PROXIES_CONFIAVEIS:
        encaminhado = (
            meta.get("HTTP_X_REAL_IP")
            or meta.get("HTTP_CF_CONNECTING_IP")
            or (meta.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip() or None)
        )
        remoto = _normalizar_ip(encaminhado or "") or remoto
        porta = meta.get("HTTP_X_REAL_PORT", porta)
    return remoto, _porta(porta)


def extrair_cabecalhos(request):
    cab = {}
    for chave, valor in request.META.items():
        if chave.startswith("HTTP_") and chave not in CABECALHOS_IGNORADOS:
            nome = chave[5:].replace("_", "-").title()
            cab[nome] = str(valor)[:1000]
    return cab


def provavel_robo(user_agent, metodo):
    if metodo == "HEAD":
        return True
    ua = (user_agent or "").lower()
    if not ua:
        return True
    return any(a in ua for a in ASSINATURAS_ROBO)


@lru_cache(maxsize=2)
def _leitor(caminho):
    try:
        import geoip2.database
        return geoip2.database.Reader(caminho)
    except Exception:
        return None


def geolocalizar(ip):
    """Consulta local (offline) às bases GeoLite2. Nada é enviado à internet."""
    resultado = {}
    try:
        obj = ipaddress.ip_address(ip)
    except ValueError:
        return {"erro": "IP inválido"}
    if obj.is_private or obj.is_loopback or obj.is_reserved:
        return {"observacao": "IP privado/local — sem geolocalização pública"}

    cidade = _leitor(settings.GEOIP_CITY_DB)
    if cidade:
        try:
            r = cidade.city(ip)
            resultado.update({
                "pais": r.country.name,
                "pais_iso": r.country.iso_code,
                "estado": r.subdivisions.most_specific.name,
                "cidade": r.city.name,
                "latitude": r.location.latitude,
                "longitude": r.location.longitude,
                "raio_precisao_km": r.location.accuracy_radius,
            })
        except Exception:
            resultado["cidade_erro"] = "não encontrado na base"
    asn = _leitor(settings.GEOIP_ASN_DB)
    if asn:
        try:
            r = asn.asn(ip)
            resultado.update({"asn": r.autonomous_system_number,
                              "provedor": r.autonomous_system_organization})
        except Exception:
            resultado["asn_erro"] = "não encontrado na base"
    if not cidade and not asn:
        resultado["observacao"] = "bases GeoLite2 não instaladas"
    return resultado
