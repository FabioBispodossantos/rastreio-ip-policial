# casos — Tarefas de Implementação

## Pré-requisitos
- [ ] Perfis criados; usuário com permissão de Caso.

## Tarefas
- [ ] T-01, Modelo Caso com procedimento único e dados da decisão
  - Origem: `core/models.py:58-76`
  - Confiança: 🟢
- [ ] T-02, Método `autorizacao_vigente()`
  - Origem: `core/models.py:85`
  - Pronto: expira após validade
  - Confiança: 🟢
- [ ] T-03, Isolamento por responsável no painel
  - Origem: `core/admin.py` (CasoAdmin.get_queryset)
  - Confiança: 🟢

## Tarefas de Teste
- [ ] TT-01, Decisão vencida bloqueia captura (`test_decisao_vencida_bloqueia`).
- [ ] TT-02, Caso exige número de procedimento único.

## Ordem Sugerida
1. T-01 → T-02 → T-03.

## Lacunas Pendentes (🔴)
- Decidir se decisões judiciais viram entidade própria com histórico de prorrogações.
