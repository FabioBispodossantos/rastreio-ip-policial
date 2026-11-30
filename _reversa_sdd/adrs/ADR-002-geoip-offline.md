# ADR-002 — Geolocalização offline (GeoLite2)

**Status:** Aceito 🟢 · **Evidência:** `core/utils.py:92`

## Contexto
Enviar o IP investigado a um serviço externo de geolocalização vazaria a investigação.

## Decisão
Usar as bases MaxMind GeoLite2 (`.mmdb`) localmente; a consulta não faz rede.
Sem as bases, o sistema funciona, apenas sem geolocalização.

## Consequências
- (+) Sigilo da investigação preservado (LGPD art. 4º §1º; Lei 12.850 art. 20).
- (+) Sem dependência de API externa / latência.
- (−) Precisão limitada (cidade/provedor) e bases exigem atualização periódica.
