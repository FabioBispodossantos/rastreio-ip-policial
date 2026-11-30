# provedor-rdap — Design Técnico

## Interface
| Símbolo | Assinatura | Retorno |
|---------|-----------|---------|
| `consultar_rdap` | `(ip, pais_iso=None)` | dict (ou RuntimeError) |
| `enriquecer` | `(captura, usuario, request, forcar)` | ConsultaProvedor |

## Fluxo Principal
1. Rejeita IP não-global. 🟢 (`core/provedor.py:40`)
2. Fontes: `rdap.registro.br/ip/<ip>` (BR) → `rdap.org/ip/<ip>`. 🟢
3. `_baixar` segue redirecionamentos; valida `objectClassName == "ip network"`. 🟢
4. `extrair()` lê vCard: registrant (titular/CNPJ), abuse (e-mail), bloco, ASN. 🟢
5. Guarda `resposta_bruta` + `hash_resposta` (SHA-256). 🟢
6. `enriquecer` cacheia por `RDAP_CACHE_DIAS` e audita `consultou_rdap`. 🟢

## Fluxos Alternativos
- **registro.br 404:** cai no rdap.org/RIR. 🟢
- **Timeout/sem rede:** `sucesso=false`, erro gravado, relatório segue sem titular. 🟢
- **IP privado:** não consulta.

## Decisões de Design
| Decisão | Evidência | Confiança |
|---------|-----------|-----------|
| RDAP em vez de WHOIS | `core/provedor.py` | 🟢 |
| Cache de 30 dias por IP | `core/provedor.py:190` | 🟢 |

## Riscos e Lacunas
- 🟡 Formatos RDAP variam entre RIRs; `extrair` cobre registro.br e casos comuns.
