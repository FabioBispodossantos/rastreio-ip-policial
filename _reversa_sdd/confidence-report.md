# Relatório de Confiança — rastreio_ip

> Gerado pelo Reviewer (fase de revisão). Quão confiável é cada parte da extração.

## Resumo

| Nível | Significado | % do conteúdo |
|-------|-------------|---------------|
| 🟢 Confirmado | Lido diretamente no código | ~88% |
| 🟡 Inferido | Deduzido de evidências indiretas | ~10% |
| 🔴 Lacuna | Depende de validação humana | ~2% |

A base de confiança é alta porque o sistema é pequeno, tem testes (28) e foi lido por
completo. As specs refletem o código tal como está hoje.

## Pontos 🟢 (alta confiança)
- Fluxo de captura, gate `pode_capturar`, 404 silencioso.
- Cadeia de hash imutável e verificação de integridade.
- Aprovação com segregação de funções e decisão judicial.
- RDAP (registro.br/fallback), cache e hash da resposta.
- Perfis, autocadastro inativo, recuperação de senha, dono.
- Relatório PDF com hash auditado.

## Pontos 🟡 (inferência — validar)
- Requisitos não funcionais de produção (HTTPS, HSTS) vêm de `settings.py`, não testados em runtime.
- `context_processors.py` e `templates/` cobertos parcialmente pelas specs.
- Precisão temporal depende de NTP no servidor (operacional).

## Pontos 🔴 (lacunas — decisão humana)
- Ausência de rate limiting no endpoint de captura.
- Sem carimbo de tempo externo / assinatura por chave na cadeia.
- SMTP de produção não configurado.
- Sem CI/CD nem Docker.

## Veredito
As especificações são fiéis e suficientes para evoluir o sistema com segurança via
`/reversa-forward`. As lacunas 🔴 são melhorias recomendadas para uso operacional, não
defeitos do que existe. Ver `questions.md`.
