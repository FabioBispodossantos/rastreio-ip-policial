# ADR-006 — Painel sobre o Django admin

**Status:** Aceito 🟢 · **Evidência:** `core/admin.py`, `config/urls.py:35`, `templates/admin/`

## Contexto
É preciso um painel com CRUD, permissões, ações em lote e auditoria, com baixo custo.

## Decisão
Reaproveitar o Django admin como painel operacional, em caminho configurável
(`ADMIN_PATH`, não `/admin/`), com templates customizados (login, cadastro, base_site)
e ações de aprovação. Modelos sensíveis são somente-leitura.

## Consequências
- (+) Entrega rápida, permissões e auditoria integradas.
- (+) Caminho não óbvio reduz superfície de ataque automatizado.
- (−) Aparência/UX limitadas ao admin — aceitável para uso interno.
- 🟡 Avaliar front-end dedicado se houver uso por equipes maiores.
