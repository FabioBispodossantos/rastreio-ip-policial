# links — Tarefas de Implementação

## Pré-requisitos
- [ ] Modelo Caso disponível; perfis criados (`criar_perfis`).

## Tarefas
- [ ] T-01, Modelo Link com Status e campos de controle read-only
  - Origem: `core/models.py:97-117`
  - Confiança: 🟢
- [ ] T-02, Ação aprovar com segregação de funções e decisão vigente
  - Origem: `core/admin.py:110-133`
  - Pronto: criador não aprova; sem decisão não ativa
  - Confiança: 🟢
- [ ] T-03, Ações rejeitar/encerrar auditadas
  - Origem: `core/admin.py:145-150`
  - Confiança: 🟢
- [ ] T-04, Travar campos após aprovação
  - Origem: `core/admin.py` (get_readonly_fields)
  - Confiança: 🟢

## Tarefas de Teste
- [ ] TT-01, Chefe aprova e gera auditoria (`AprovacaoTeste`).
- [ ] TT-02, Criador não aprova o próprio link.

## Ordem Sugerida
1. T-01 → T-02 → T-03 → T-04.

## Lacunas Pendentes (🔴)
- Avaliar job que marque ENCERRADO links vencidos (housekeeping).
