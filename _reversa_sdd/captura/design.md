# captura — Design Técnico

## Interface
| Método | Caminho | Entrada | Saída | Status |
|--------|---------|---------|-------|--------|
| GET | `/r/<token>` | token na URL | 302 redirect | 302, 404 |

## Fluxo Principal
1. `Link.objects.filter(token=token).select_related("caso").first()` — `core/views.py:31`. 🟢
2. Se `None` ou `not pode_capturar()` → `Http404` sem efeito colateral. 🟢
3. `extrair_ip_porta(request)` → IP e porta (respeita `PROXIES_CONFIAVEIS`). 🟢
4. Monta cabeçalhos (`extrair_cabecalhos`), geo (`geolocalizar`), robô (`provavel_robo`). 🟢
5. `Captura.objects.create(...)` → `RegistroEncadeado.save` calcula hash. 🟢
6. `HttpResponseRedirect(link.destino)` + `Referrer-Policy: no-referrer`. 🟢

## Fluxos Alternativos
- **Link inválido:** 404 genérico, nada gravado.
- **IP privado/local:** `geo` recebe observação "sem geolocalização pública".
- **Sem proxy confiável:** usa `REMOTE_ADDR`, ignora cabeçalhos encaminhados forjados.
- **Atrás de proxy confiável:** usa o IP encaminhado, na ordem `X-Real-IP` (Nginx) →
  `CF-Connecting-IP` (túnel Cloudflare) → `X-Forwarded-For` (1º hop). 🟢 (`core/utils.py:50`)

## Dependências
- `core/utils.py` (ip/porta, robô, geo, hash).
- `core/models.py` (Link, Captura).

## Decisões de Design
| Decisão | Evidência | Confiança |
|---------|-----------|-----------|
| 404 silencioso para link inválido | `core/views.py:33` | 🟢 |
| Endpoint rápido, sem lógica de negócio extra | `core/views.py:25-54` | 🟢 |

## Riscos e Lacunas
- 🔴 Sem rate limiting / proteção contra enumeração de tokens.
- 🟡 Porta vazia no runserver (só vem atrás do Nginx).
