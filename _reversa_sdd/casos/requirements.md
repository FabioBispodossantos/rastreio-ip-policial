# casos

## Visão Geral
Procedimento formal que autoriza e agrupa links. Guarda os dados da decisão judicial
que legitima a captura.

## Responsabilidades
- Registrar procedimento (número, tipo, unidade, responsável).
- Guardar decisão judicial (número, vara, validade, PDF).
- Fornecer a trava legal `autorizacao_vigente()`.
- Isolar visibilidade por responsável.

## Regras de Negócio
- Sem Caso não há Link (RN-01). 🟢
- `autorizacao_vigente()` = tem decisão e validade não expirada. 🟢
- Agente vê só os próprios casos; chefe/auditor veem todos (RN-08). 🟢

## Requisitos Funcionais
| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Criar caso com procedimento único | Must | `numero_procedimento` único |
| RF-02 | Registrar decisão judicial | Must | número/vara/validade salvos |
| RF-03 | Expor autorização vigente | Must | expira após a validade |
| RF-04 | Isolar casos por responsável | Must | agente não vê caso de outro |

## Critérios de Aceitação
```gherkin
Dado um caso com decisão válida até amanhã
Então autorizacao_vigente() é verdadeira
Dado um caso com decisão vencida ontem
Então autorizacao_vigente() é falsa
```

## Rastreabilidade de Código
| Arquivo | Símbolo | Cobertura |
|---------|---------|-----------|
| `core/models.py:58` | `Caso` | 🟢 |
| `core/models.py:85` | `autorizacao_vigente` | 🟢 |
| `core/admin.py` | `CasoAdmin.get_queryset` | 🟢 |
