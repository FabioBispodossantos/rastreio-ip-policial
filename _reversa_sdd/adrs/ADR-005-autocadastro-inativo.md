# ADR-005 — Autocadastro cria conta inativa

**Status:** Aceito 🟢 · **Evidência:** `core/forms.py`, `core/views.py:204`

## Contexto
Num sistema policial, cadastro aberto não pode liberar acesso automaticamente.

## Decisão
O autocadastro cria o usuário com `is_active=False`, `is_staff=False` e sem grupo.
Um administrador precisa ativar e atribuir o perfil. A solicitação é auditada.

## Consequências
- (+) Conveniência de autosserviço sem abrir mão do controle.
- (+) Rastreabilidade (ação `solicitou_conta`).
- (−) Exige passo manual de aprovação — intencional.
