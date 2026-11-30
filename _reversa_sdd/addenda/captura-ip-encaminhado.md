# Adendo — captura: IP real atrás de túnel/proxy

> Evolução registrada no fluxo forward do Reversa (ancorada na spec `captura`).
> Data: 2026-11-30. Autorizada por Fábio.

## Motivação
Permitir teste e operação atrás de túnel (Cloudflare) e outros proxies além do Nginx,
capturando o **IP real** do visitante, não o `127.0.0.1` do proxy local.

## Mudança
`core/utils.py :: extrair_ip_porta` passou a aceitar, **somente de um proxy confiável**
(`PROXIES_CONFIAVEIS`), os cabeçalhos na ordem:
1. `X-Real-IP` / `X-Real-Port` (Nginx — inclui a porta de origem)
2. `CF-Connecting-IP` (túnel Cloudflare)
3. `X-Forwarded-For` (primeiro hop)

Comportamento anterior (Nginx) preservado — `X-Real-IP` tem precedência. A proteção
anti-spoofing (RN-11) permanece: cabeçalhos só são lidos de proxy confiável.

## Rastreabilidade
- Código: `core/utils.py:50`
- Spec: `captura/requirements.md` (RF-06), `captura/design.md` (Fluxos Alternativos)
- Testes: `IpEncaminhadoTeste` (4 casos) — total do projeto: 32 testes 🟢

## Nota
A **porta de origem** só vem com Nginx (`X-Real-Port`); o cloudflared não repassa a porta,
então em teste por túnel a porta fica vazia. Para individualização sob CGNAT em produção,
manter o Nginx com `X-Real-Port`.
