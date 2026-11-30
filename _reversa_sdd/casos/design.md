# casos — Design Técnico

## Interface (modelo)
| Símbolo | Assinatura | Retorno | Observação |
|---------|-----------|---------|------------|
| `Caso.autorizacao_vigente` | `()` | bool | base da trava legal |

## Fluxo
1. Caso criado com `responsavel` = usuário atual (se não informado). 🟢
2. Decisão judicial preenchida (número, vara, validade, PDF opcional). 🟢
3. `autorizacao_vigente()`: `decisao_numero` presente **e** (`decisao_validade` ausente ou ≥ hoje). 🟢 (`core/models.py:85`)
4. `Link.pode_capturar()` e a ação de aprovação consomem essa verdade. 🟢

## Estado Interno
Decisão é parte do Caso (não entidade separada) — simplicidade. 🟡 (candidato a extrair se houver múltiplas decisões por caso).

## Decisões de Design
| Decisão | Evidência | Confiança |
|---------|-----------|-----------|
| Isolamento por responsável | `core/admin.py` get_queryset | 🟢 |
| FK PROTECT para preservar histórico | `core/models.py:69` | 🟢 |

## Riscos e Lacunas
- 🟡 Uma decisão por caso; prorrogações exigem editar a validade (sem histórico de versões).
