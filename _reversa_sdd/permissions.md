# Matriz de Permissões — rastreio_ip

> Gerado pelo Detective. Fonte: `core/management/commands/criar_perfis.py`, `core/admin.py`.

## Perfis (grupos)

| Perfil | Descrição |
|--------|-----------|
| Agente | Cria casos e links; vê apenas os próprios; não aprova. |
| Chefe | Aprova/rejeita/encerra links; vê tudo; gera relatórios. |
| Auditor | Somente leitura, inclusive da trilha de auditoria. |
| Dono (superusuário) | Acesso total; criado por `criar_dono`. |

## Matriz ação × perfil

| Ação | Agente | Chefe | Auditor | Conf. |
|------|:------:|:-----:|:-------:|-------|
| Criar/editar Caso | ✅ (próprio) | ✅ (todos) | — | 🟢 |
| Criar Link | ✅ | ✅ | — | 🟢 |
| Aprovar/ativar Link | — | ✅ | — | 🟢 |
| Rejeitar/encerrar Link | — | ✅ | — | 🟢 |
| Aprovar o próprio Link | ❌ (bloqueado) | ❌ (bloqueado) | — | 🟢 |
| Ver Capturas | ✅ (próprias) | ✅ (todas) | ✅ | 🟢 |
| Gerar relatório PDF | — | ✅ | — | 🟢 |
| Consultar RDAP | ✅ | ✅ | ✅ (leitura) | 🟡 |
| Ver Auditoria | — | — | ✅ | 🟢 |

## Permissões Django relevantes

| Codename | Concede |
|----------|---------|
| `aprovar_link` | aprovar/rejeitar/encerrar (`core/admin.py:106`) |
| `gerar_relatorio` | acessar `/relatorio/link/<pk>.pdf` (`core/views.py:64`) |
| `ver_todos_casos` | enxergar casos de todos os agentes (`core/admin.py`) |
| `view_auditoria` | ler a trilha (perfil Auditor) |

## Regras transversais

- Isolamento por `responsavel` em Casos/Capturas, salvo `ver_todos_casos`. 🟢
- Relatório exige login **e** permissão `gerar_relatorio`; sem ela → 403. 🟢
- 2FA (TOTP) opcional por `EXIGIR_2FA`; quando ativo, relatório exige sessão verificada. 🟢
