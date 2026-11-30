# integridade-auditoria — Tarefas de Implementação

## Pré-requisitos
- [ ] Banco com suporte a transação (`select_for_update`).

## Tarefas
- [ ] T-01, Base RegistroEncadeado (hash, bloqueio de update/delete)
  - Origem: `core/models.py:30-55`
  - Confiança: 🟢
- [ ] T-02, Hash canônico determinístico
  - Origem: `core/utils.py:23-28`
  - Confiança: 🟢
- [ ] T-03, Trilha de auditoria + sinais de login
  - Origem: `core/auditoria.py`, `core/sinais.py`
  - Confiança: 🟢
- [ ] T-04, Comando de verificação de integridade
  - Origem: `core/management/commands/verificar_integridade.py`
  - Confiança: 🟢

## Tarefas de Teste
- [ ] TT-01, Não altera nem apaga (`ImutabilidadeTeste`).
- [ ] TT-02, Adulteração é detectada pelo comando.

## Ordem Sugerida
1. T-01 → T-02 → T-03 → T-04.

## Lacunas Pendentes (🔴)
- Avaliar timestamping/assinatura e verificação agendada com alerta.
