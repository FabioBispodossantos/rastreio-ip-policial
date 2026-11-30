# Máquinas de Estado — rastreio_ip

> Gerado pelo Detective. Fonte: `core/models.py:98` (Link.Status), `core/admin.py`.

## Ciclo de vida do Link

```mermaid
stateDiagram-v2
    [*] --> PENDENTE: criar Link (Agente)
    PENDENTE --> ATIVO: aprovar (Chefe, ≠ criador, decisão vigente)
    PENDENTE --> REJEITADO: rejeitar (Chefe)
    ATIVO --> ENCERRADO: encerrar (Chefe)
    ATIVO --> ATIVO: captura (enquanto válido e autorizado)
    REJEITADO --> [*]
    ENCERRADO --> [*]
```

### Transições e guardas

| De | Para | Ação | Guarda | Conf. |
|----|------|------|--------|-------|
| — | PENDENTE | criar | vinculado a um Caso | 🟢 |
| PENDENTE | ATIVO | aprovar | permissão `aprovar_link`; aprovador ≠ criador; decisão vigente | 🟢 |
| PENDENTE | REJEITADO | rejeitar | permissão `aprovar_link` | 🟢 |
| ATIVO | ENCERRADO | encerrar | permissão `aprovar_link` | 🟢 |
| ATIVO | ATIVO | capturar | `pode_capturar()`: ativo + dentro da validade + decisão vigente | 🟢 |

Captura só ocorre no estado **ATIVO** (`core/views.py:33`, `core/models.py:133`). 🟢

## Ciclo de vida da Conta de usuário

```mermaid
stateDiagram-v2
    [*] --> SOLICITADA: autocadastro (is_active=false)
    SOLICITADA --> ATIVA: admin aprova (is_active + is_staff + grupo)
    ATIVA --> ATIVA: login / recuperar senha
    ATIVA --> INATIVA: admin desativa
```

| De | Para | Ação | Guarda | Conf. |
|----|------|------|--------|-------|
| — | SOLICITADA | autocadastro | e-mail válido (e domínio permitido, se configurado) | 🟢 |
| SOLICITADA | ATIVA | aprovação do admin | ação manual em Usuários | 🟢 |
| ATIVA | — | recuperação de senha | só contas ativas recebem e-mail | 🟢 |

## Consulta RDAP (resultado)

```mermaid
stateDiagram-v2
    [*] --> TENTATIVA
    TENTATIVA --> SUCESSO: registro.br/RIR respondeu bloco IP
    TENTATIVA --> FALHA: timeout / sem rede / IP privado
    SUCESSO --> REAPROVEITADA: mesmo IP < 30 dias
```
