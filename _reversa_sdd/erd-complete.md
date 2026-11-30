# ERD — Modelo de Dados Completo

> Gerado pelo Architect. Fonte: `core/models.py`, migrations. Confiança 🟢.

```mermaid
erDiagram
    USER ||--o{ CASO : "responsavel"
    USER ||--o{ LINK : "criado_por"
    USER ||--o{ LINK : "aprovado_por"
    CASO ||--o{ LINK : "tem"
    LINK ||--o{ CAPTURA : "registra"
    CAPTURA ||--o{ CONSULTA_PROVEDOR : "enriquece"

    CASO {
        string numero_procedimento UK
        string tipo
        string unidade
        fk responsavel
        string decisao_numero
        string decisao_vara
        date decisao_validade
        file decisao_arquivo
        datetime criado_em
    }
    LINK {
        string token UK
        fk caso
        url destino
        text finalidade
        datetime validade
        string status
        fk criado_por
        fk aprovado_por
        datetime aprovado_em
    }
    CAPTURA {
        string hash_anterior
        string hash_registro UK
        fk link
        datetime data_hora_utc
        string ip
        int porta_origem
        string metodo
        string caminho
        text user_agent
        json cabecalhos
        json geo
        bool provavel_robo
    }
    CONSULTA_PROVEDOR {
        string hash_anterior
        string hash_registro UK
        fk captura
        bool sucesso
        string titular_nome
        string titular_documento
        string bloco
        string asn
        string email_abuso
        json resposta_bruta
        string hash_resposta
    }
    AUDITORIA {
        string hash_anterior
        string hash_registro UK
        datetime data_hora_utc
        string usuario
        string acao
        string objeto
        json detalhes
        string ip_agente
    }
```

## Relações e integridade referencial

| Relação | Tipo | on_delete | Conf. |
|---------|------|-----------|-------|
| Caso → User (responsavel) | N:1 | PROTECT | 🟢 |
| Link → Caso | N:1 | PROTECT | 🟢 |
| Link → User (criado_por / aprovado_por) | N:1 | PROTECT | 🟢 |
| Captura → Link | N:1 | PROTECT | 🟢 |
| ConsultaProvedor → Captura | N:1 | PROTECT | 🟢 |

`PROTECT` impede apagar um registro que tenha dependentes — coerente com a preservação da prova. 🟢
`AUDITORIA` não tem FK (usuario é string) para sobreviver à eventual remoção do usuário. 🟢
