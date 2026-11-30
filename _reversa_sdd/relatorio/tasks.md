# relatorio — Tarefas de Implementação

## Pré-requisitos
- [ ] reportlab instalado; permissão `gerar_relatorio` atribuída ao Chefe.

## Tarefas
- [ ] T-01, View protegida por login + permissão
  - Origem: `core/views.py:63-65`
  - Confiança: 🟢
- [ ] T-02, Montagem do PDF (tabela + integridade)
  - Origem: `core/views.py:65-...`
  - Confiança: 🟢
- [ ] T-03, Bloco "Dados para requisição ao provedor"
  - Origem: `core/views.py`
  - Pronto: IP+porta+horário por acesso humano
  - Confiança: 🟢
- [ ] T-04, Auditar geração com hash do PDF
  - Origem: `core/views.py` (gerou_relatorio)
  - Confiança: 🟢

## Tarefas de Teste
- [ ] TT-01, Chefe gera PDF válido e audita (`test_relatorio_pdf`).
- [ ] TT-02, Agente sem permissão recebe 403.

## Ordem Sugerida
1. T-01 → T-02 → T-03 → T-04.

## Lacunas Pendentes (🔴)
- Avaliar assinatura digital (PAdES) do PDF para cartório/juízo.
