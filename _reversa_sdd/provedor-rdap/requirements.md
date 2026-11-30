# provedor-rdap

## Visão Geral
Identifica o titular do bloco IP (o provedor a ser oficiado) via RDAP: razão social,
CNPJ, representante, bloco, ASN, contato de abuso.

## Responsabilidades
- Consultar registro.br (BR) e rdap.org (demais) por RDAP.
- Extrair e normalizar os dados do titular.
- Guardar a resposta bruta com SHA-256 (valor probatório) e reaproveitar por 30 dias.

## Regras de Negócio
- IP privado/reservado não é consultado. 🟢
- Consulta pode ser desligada (`CONSULTA_RDAP_ATIVA=False`) em operação sensível (RN-13). 🟢
- Resultado é registro imutável encadeado. 🟢

## Requisitos Funcionais
| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Consultar titular por RDAP | Must | Titular/CNPJ extraídos de IP BR |
| RF-02 | Fallback para RIR via rdap.org | Should | IP não-BR resolve no RIR |
| RF-03 | Guardar resposta bruta + hash | Must | `hash_resposta` preenchido |
| RF-04 | Reaproveitar consulta < 30 dias | Could | Sem nova rede para mesmo IP |
| RF-05 | Registrar falha sem quebrar fluxo | Must | `sucesso=false`, erro gravado |

## Critérios de Aceitação
```gherkin
Dado um IP brasileiro público
Quando consultar_rdap é chamado
Então titular_nome e titular_documento são preenchidos
E hash_resposta guarda o SHA-256 do corpo
```

## Rastreabilidade de Código
| Arquivo | Símbolo | Cobertura |
|---------|---------|-----------|
| `core/provedor.py:38` | `consultar_rdap` | 🟢 |
| `core/provedor.py:136` | `extrair` | 🟢 |
| `core/provedor.py:190` | `enriquecer` | 🟢 |
