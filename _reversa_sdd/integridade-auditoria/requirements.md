# integridade-auditoria

## Visão Geral
Garante a cadeia de custódia: registros imutáveis encadeados por SHA-256 e trilha de
auditoria de todas as ações sensíveis.

## Responsabilidades
- Encadear Captura, ConsultaProvedor e Auditoria por hash.
- Impedir edição e exclusão desses registros.
- Verificar a integridade sob demanda.
- Registrar login/logout/falhas e ações no painel.

## Regras de Negócio
- Nenhum update/delete nesses registros (RN-06). 🟢
- `hash[n] = SHA256(hash[n-1] + json_canônico(dados[n]))`. 🟢
- Toda ação sensível é auditada (RN-10). 🟢

## Requisitos Funcionais
| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Encadear registros por hash | Must | `hash_registro` deriva do anterior |
| RF-02 | Proibir update/delete | Must | `PermissionDenied` ao tentar |
| RF-03 | Verificar cadeia | Must | comando aponta adulteração |
| RF-04 | Auditar logins e ações | Must | linhas de auditoria criadas |

## Critérios de Aceitação
```gherkin
Dada uma captura gravada
Quando tento salvá-la de novo ou apagá-la
Então recebo PermissionDenied

Dado um registro alterado direto no banco
Quando rodo verificar_integridade
Então ele reporta a adulteração e sai com erro
```

## Rastreabilidade de Código
| Arquivo | Símbolo | Cobertura |
|---------|---------|-----------|
| `core/models.py:30` | `RegistroEncadeado` | 🟢 |
| `core/utils.py:28` | `calcular_hash` | 🟢 |
| `core/auditoria.py` | `registrar` | 🟢 |
| `core/management/commands/verificar_integridade.py` | comando | 🟢 |
