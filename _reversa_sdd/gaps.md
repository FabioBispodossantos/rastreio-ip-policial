# Lacunas (gaps) — rastreio_ip

> Gerado pelo Reviewer. Itens ausentes no sistema atual, priorizados.

| # | Lacuna | Impacto | Prioridade | Unit afetada |
|---|--------|---------|------------|--------------|
| G-01 | Sem rate limiting no `/r/<token>` | Enumeração de tokens / abuso | Alta | captura |
| G-02 | Sem timestamping/assinatura externa na cadeia | Força probatória extra | Alta | integridade-auditoria |
| G-03 | SMTP de produção não configurado | Recuperação de senha real | Alta | contas-acesso |
| G-04 | PDF sem assinatura digital | Juntada formal | Média | relatorio |
| G-05 | Sem CI/CD nem Docker | Deploy padronizado | Média | (infra) |
| G-06 | Verificação de integridade manual | Alerta automático de quebra | Média | integridade-auditoria |
| G-07 | Versão do Django em faixa ampla | Reprodutibilidade | Baixa | (deps) |
| G-08 | Decisão judicial sem histórico de prorrogação | Rastreabilidade legal | Baixa | casos |

> Nenhuma lacuna indica defeito no que já funciona — são incrementos para uso operacional.
> Cada item vira uma feature de `/reversa-forward` quando priorizado.
