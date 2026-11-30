# Perguntas para Validação Humana — rastreio_ip

> Gerado pelo Reviewer. Decisões que dependem de você (Fábio) e da assessoria jurídica
> antes do uso operacional na Diretoria de Inteligência.

## Segurança técnica
1. Quer **rate limiting** / bloqueio por tentativa de varredura no endpoint `/r/<token>`? (🔴)
2. A cadeia de custódia deve ter **carimbo de tempo externo (timestamping)** e/ou **assinatura por chave** do órgão, além do SHA-256? (🔴)
3. O **relatório PDF** deve ser **assinado digitalmente** (PAdES/ICP-Brasil) para juntada? (🔴)

## Operação
4. Qual **SMTP** do órgão usar para a recuperação de senha? (🔴)
5. Confirmar a **rede interna** (faixas IP) que pode acessar `/painel/` e `/relatorio/`. (🟡)
6. Haverá **NTP** garantido no servidor? O horário é o dado mais crítico no ofício. (🟡)
7. Quer **CI/CD** e **Docker** para padronizar o deploy no ambiente da PPDF? (🔴)

## Jurídico / governança
8. A **assessoria jurídica da PPDF** validou o uso e um **POP** (procedimento operacional padrão)? (🔴)
9. Definir **prazo de retenção e descarte** das capturas (LGPD art. 4º §1º). (🔴)
10. Manter a consulta **RDAP** ligada por padrão, ou exigir decisão explícita por caso? (🟡)

## Produto
11. Faixa de versão do Django deve ser **fixada** em produção? (🟡)
12. Decisões judiciais devem virar **entidade própria** com histórico de prorrogações? (🟡)

> Responda estas e eu evoluo o sistema via `/reversa-forward`, cada mudança ancorada nas specs.
