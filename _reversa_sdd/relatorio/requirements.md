# relatorio

## Visão Geral
Gera o relatório PDF probatório das capturas de um link, pronto para juntar aos autos e
para requisitar dados ao provedor.

## Responsabilidades
- Listar capturas com IP, porta, horário (UTC e Brasília), geo, titular, user-agent, hash.
- Produzir bloco "Dados para requisição ao provedor" (IP + porta + horário com fuso).
- Reportar integridade da cadeia e gravar o hash do PDF na auditoria.

## Regras de Negócio
- Exige login e permissão `gerar_relatorio` (RN); sem ela, 403. 🟢
- Enriquece titular via RDAP se `RDAP_NO_RELATORIO`. 🟢
- Hash do PDF é auditado (RN-14). 🟢

## Requisitos Funcionais
| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Gerar PDF das capturas | Must | PDF válido (%PDF) |
| RF-02 | Bloco de requisição ao provedor | Must | IP+porta+horário por acesso humano |
| RF-03 | Exigir permissão gerar_relatorio | Must | sem permissão → 403 |
| RF-04 | Auditar geração com hash do PDF | Must | ação `gerou_relatorio` + hash |
| RF-05 | Reportar integridade da cadeia | Should | status íntegra/adulterada |

## Critérios de Aceitação
```gherkin
Dado um chefe com permissão e um link com capturas
Quando acessa /relatorio/link/<pk>.pdf
Então recebe um PDF com a tabela e o bloco de requisição
E a auditoria registra o hash do PDF

Dado um agente sem permissão gerar_relatorio
Quando acessa o relatório
Então recebe 403
```

## Rastreabilidade de Código
| Arquivo | Símbolo | Cobertura |
|---------|---------|-----------|
| `core/views.py:65` | `relatorio_pdf` | 🟢 |
| `config/urls.py:37` | rota do relatório | 🟢 |
