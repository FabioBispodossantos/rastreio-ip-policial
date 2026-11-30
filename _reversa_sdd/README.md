# Especificações SDD — Sistema de Captura de IP (rastreio_ip)

> Extração gerada pelo pipeline Reversa (Discovery) sobre o código existente.
> Nível de documentação: **completo**. Idioma: Português. Data: 2026-11-30.
>
> Estas specs são **contratos operacionais**: descrevem o sistema com fidelidade ao
> código, para que qualquer agente de IA (ou pessoa) evolua o software sem se perder
> nem quebrar o que já existe. Legenda de confiança: 🟢 confirmado · 🟡 inferido · 🔴 lacuna.

## Mapa da extração

### Reconhecimento (Scout)
- [`inventory.md`](inventory.md) — inventário e módulos
- [`dependencies.md`](dependencies.md) — dependências

### Escavação (Archaeologist)
- [`code-analysis.md`](code-analysis.md) — algoritmos e fluxos por módulo
- [`data-dictionary.md`](data-dictionary.md) — dicionário de dados

### Interpretação (Detective + Architect)
- [`domain.md`](domain.md) — regras de negócio e **regras legais**
- [`permissions.md`](permissions.md) — matriz de permissões
- [`state-machines.md`](state-machines.md) — ciclos de vida
- [`adrs/`](adrs/README.md) — 6 decisões de arquitetura
- [`architecture.md`](architecture.md) — visão arquitetural
- [`c4-context.md`](c4-context.md) · [`c4-containers.md`](c4-containers.md) · [`c4-components.md`](c4-components.md) — C4
- [`erd-complete.md`](erd-complete.md) — modelo de dados (ERD)

### Geração (Writer) — specs pasta-por-módulo
| Módulo | requirements | design | tasks |
|--------|:---:|:---:|:---:|
| captura | [r](captura/requirements.md) | [d](captura/design.md) | [t](captura/tasks.md) |
| links | [r](links/requirements.md) | [d](links/design.md) | [t](links/tasks.md) |
| casos | [r](casos/requirements.md) | [d](casos/design.md) | [t](casos/tasks.md) |
| provedor-rdap | [r](provedor-rdap/requirements.md) | [d](provedor-rdap/design.md) | [t](provedor-rdap/tasks.md) |
| integridade-auditoria | [r](integridade-auditoria/requirements.md) | [d](integridade-auditoria/design.md) | [t](integridade-auditoria/tasks.md) |
| contas-acesso | [r](contas-acesso/requirements.md) | [d](contas-acesso/design.md) | [t](contas-acesso/tasks.md) |
| relatorio | [r](relatorio/requirements.md) | [d](relatorio/design.md) | [t](relatorio/tasks.md) |

- [`traceability/code-spec-matrix.md`](traceability/code-spec-matrix.md) — rastreabilidade código ↔ spec

### Revisão (Reviewer)
- [`confidence-report.md`](confidence-report.md) — níveis de confiança
- [`gaps.md`](gaps.md) — lacunas priorizadas
- [`questions.md`](questions.md) — perguntas para validação humana

## Como usar daqui para frente
- Para **evoluir** o sistema: responda `questions.md` e use `/reversa-forward` (cada mudança ancorada nas specs).
- Para **documentação visual**: `/reversa-docs`.
- Mantenha as specs vivas: após entregar uma feature, `/reversa-sync` converge a mudança para cá.
