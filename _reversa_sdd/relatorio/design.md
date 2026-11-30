# relatorio — Design Técnico

## Interface
| Método | Caminho | Guarda | Saída |
|--------|---------|--------|-------|
| GET | `/relatorio/link/<pk>.pdf` | login + `gerar_relatorio` | application/pdf |

## Fluxo Principal (`core/views.py:65`)
1. Decoradores exigem login e permissão `gerar_relatorio`. 🟢 (`:63`)
2. (2FA) se `EXIGIR_2FA`, exige sessão verificada. 🟢
3. Carrega link + capturas; valida visibilidade (responsável/ver_todos). 🟢
4. Se `RDAP_NO_RELATORIO`, `enriquecer()` capturas humanas sem titular. 🟢
5. Monta PDF (ReportLab): cabeçalho, tabela de capturas, bloco de requisição, integridade. 🟢
6. Calcula `hash_pdf` e audita `gerou_relatorio`. 🟢
7. Responde com `Content-Disposition: attachment` e header `X-Hash-SHA256`. 🟢

## Fluxos Alternativos
- **Sem permissão:** 403. 🟢
- **RDAP indisponível:** mostra provedor da geo ou "não identificado". 🟢

## Decisões de Design
| Decisão | Evidência | Confiança |
|---------|-----------|-----------|
| Hash do PDF na auditoria | `core/views.py` (gerou_relatorio) | 🟢 |
| Bloco pronto para o ofício | `core/views.py` | 🟢 |

## Riscos e Lacunas
- 🟡 Porta "n/i" quando capturada fora de produção (sem Nginx).
