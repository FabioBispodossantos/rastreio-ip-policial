# links

## Visão Geral
Ciclo de vida do link rastreador: criação, aprovação hierárquica, ativação, encerramento.

## Responsabilidades
- Criar links vinculados a um Caso, com destino, finalidade e validade.
- Aplicar aprovação por dois atores e segregação de funções.
- Controlar status e travar campos após aprovação.

## Regras de Negócio
- Link nasce PENDENTE; só captura após aprovação. 🟢
- Quem cria não aprova (RN-03). 🟢
- Aprovação exige decisão judicial vigente quando `EXIGIR_DECISAO_JUDICIAL`. 🟢
- Token aleatório, não adivinhável. 🟢

## Requisitos Funcionais
| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Criar link vinculado a Caso | Must | Link PENDENTE criado com token único |
| RF-02 | Aprovar/ativar link (Chefe) | Must | Status ATIVO, `aprovado_por` gravado |
| RF-03 | Impedir autoaprovação | Must | Criador não consegue aprovar |
| RF-04 | Rejeitar/encerrar link | Should | Status muda, auditado |
| RF-05 | Travar campos após aprovação | Should | caso/destino/finalidade read-only |

## Critérios de Aceitação
```gherkin
Dado um link PENDENTE criado pelo Agente A
Quando o Chefe B o aprova
Então o status vira ATIVO e aprovado_por = B

Dado um link PENDENTE criado por A
Quando A tenta aprovar
Então a aprovação é recusada e o status continua PENDENTE
```

## Rastreabilidade de Código
| Arquivo | Símbolo | Cobertura |
|---------|---------|-----------|
| `core/models.py:97` | `Link` | 🟢 |
| `core/admin.py:110-150` | ações aprovar/rejeitar/encerrar | 🟢 |
