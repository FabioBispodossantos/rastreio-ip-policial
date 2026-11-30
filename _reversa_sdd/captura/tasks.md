# captura — Tarefas de Implementação

## Pré-requisitos
- [ ] Modelos Link e Captura disponíveis (ver `data-dictionary.md`).
- [ ] `PROXIES_CONFIAVEIS` configurado em produção.

## Tarefas
- [ ] T-01, Resolver link por token e aplicar `pode_capturar()`
  - Origem: `core/views.py:31-33`
  - Pronto: link inválido retorna 404 sem gravar
  - Confiança: 🟢
- [ ] T-02, Extrair IP/porta respeitando proxy confiável
  - Origem: `core/utils.py:50`
  - Pronto: `X-Real-IP` só aceito de proxy listado
  - Confiança: 🟢
- [ ] T-03, Gravar Captura com hash encadeado
  - Origem: `core/models.py:143`, `:40`
  - Pronto: captura íntegra (`integro()` verdadeiro)
  - Confiança: 🟢
- [ ] T-04, Redirecionar com `no-referrer`
  - Origem: `core/views.py:51`
  - Confiança: 🟢

## Tarefas de Teste
- [ ] TT-01, Acesso a link ATIVO grava captura e redireciona (`CapturaTeste`).
- [ ] TT-02, Link pendente/vencido → 404 sem captura.
- [ ] TT-03, User-agent de WhatsApp marca `provavel_robo`.
- [ ] TT-04, Cabeçalho `X-Real-IP` forjado sem proxy é ignorado.

## Ordem Sugerida
1. T-01 (gate) → T-02 (dados) → T-03 (gravação) → T-04 (resposta).

## Lacunas Pendentes (🔴)
- Definir rate limiting / detecção de varredura de tokens.
