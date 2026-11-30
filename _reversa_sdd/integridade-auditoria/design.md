# integridade-auditoria — Design Técnico

## Interface
| Símbolo | Assinatura | Retorno |
|---------|-----------|---------|
| `RegistroEncadeado.save` | `()` | grava ou PermissionDenied |
| `RegistroEncadeado.integro` | `()` | bool |
| `calcular_hash` | `(hash_anterior, dados)` | hex sha256 |
| `registrar` | `(acao, usuario, objeto, detalhes, request)` | Auditoria |

## Fluxo de gravação (`core/models.py:40`)
1. Se `pk` existe → `PermissionDenied` (sem updates). 🟢
2. `select_for_update` no último registro (transação). 🟢
3. `hash_anterior` = último hash (ou HASH_INICIAL). 🟢
4. `hash_registro` = `calcular_hash(anterior, dados_para_hash())`. 🟢
5. Persiste. 🟢

## Verificação (`verificar_integridade`)
Percorre Captura, ConsultaProvedor e Auditoria em ordem; detecta elo quebrado
(registro removido/inserido) e conteúdo alterado; sai com código 1 em falha. 🟢

## Observabilidade
Auditoria registra `ip_agente`, usuário, ação, objeto e detalhes (ex.: `hash_pdf`). 🟢

## Decisões de Design
| Decisão | Evidência | Confiança |
|---------|-----------|-----------|
| JSON canônico determinístico p/ hash | `core/utils.py:23` | 🟢 |
| Auditoria sem FK de usuário (string) | `core/models.py` | 🟢 |

## Riscos e Lacunas
- 🔴 Sem carimbo de tempo externo (timestamping) nem assinatura por chave.
- 🟡 Verificação é manual/agendável; não há alarme automático de quebra.
