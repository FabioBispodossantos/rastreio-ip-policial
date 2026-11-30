# links — Design Técnico

## Interface (ações de painel)
| Ação | Guarda | Efeito |
|------|--------|--------|
| aprovar | `aprovar_link` + ≠ criador + decisão vigente | PENDENTE→ATIVO |
| rejeitar | `aprovar_link` | PENDENTE→REJEITADO |
| encerrar | `aprovar_link` | *→ENCERRADO |

## Fluxo de Aprovação (`core/admin.py:110`)
1. Checa `_pode_aprovar` (permissão). 🟢
2. Para cada link PENDENTE: valida `criado_por_id != request.user.id`. 🟢 (`:118`)
3. Valida decisão vigente se exigido. 🟢
4. Grava `status=ATIVO`, `aprovado_por`, `aprovado_em`. 🟢
5. Audita `aprovou_link`. 🟢

## Estado Interno
`status` ∈ {PENDENTE, ATIVO, REJEITADO, ENCERRADO}; campos de controle `editable=False`.
Após sair de PENDENTE, `get_readonly_fields` trava caso/destino/finalidade/validade. 🟢

## Decisões de Design
| Decisão | Evidência | Confiança |
|---------|-----------|-----------|
| Segregação de funções na aprovação | `core/admin.py:118` | 🟢 |
| Token via `secrets.token_urlsafe` | `core/models.py:23` | 🟢 |

## Riscos e Lacunas
- 🟡 Não há expiração automática de status (o link vencido apenas deixa de capturar; continua ATIVO).
