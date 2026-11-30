# captura

## Visão Geral
Registra cada acesso a um link rastreador (`/r/<token>`) e redireciona o visitante ao
destino. É o ponto onde a prova é produzida.

## Responsabilidades
- Validar se o link pode capturar (ativo, válido, autorizado).
- Registrar IP, porta, horário, user-agent, cabeçalhos, geolocalização e marcação de robô.
- Redirecionar ao destino sem vazar referer.

## Regras de Negócio
- Link inexistente, pendente, vencido ou sem decisão vigente → 404 **sem gravar nada**. 🟢
- Captura é imutável (cadeia de hash). 🟢
- IP de proxy só é aceito se o proxy for confiável. 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Registrar captura ao acessar link ATIVO | Must | Captura criada com IP/horário/hash |
| RF-02 | Não registrar nada para link inválido | Must | Resposta 404, zero capturas |
| RF-03 | Redirecionar ao `destino` após registrar | Must | HTTP 302 para a URL de destino |
| RF-04 | Marcar acessos de robô de pré-visualização | Should | `provavel_robo=true` p/ WhatsApp/bots |
| RF-05 | Capturar porta de origem (atrás de proxy) | Should | `porta_origem` preenchida em produção (Nginx) |
| RF-06 | Capturar IP real atrás de proxy/túnel confiável | Must | IP do visitante via X-Real-IP / CF-Connecting-IP / X-Forwarded-For |

## Requisitos Não Funcionais

| Tipo | Requisito | Evidência | Confiança |
|------|-----------|-----------|-----------|
| Segurança | Sem cache do endpoint | `core/views.py:24` (@never_cache) | 🟢 |
| Segurança | `Referrer-Policy: no-referrer` | `core/views.py:52` | 🟢 |
| Privacidade | GeoIP offline | `core/utils.py:92` | 🟢 |

## Critérios de Aceitação
```gherkin
Dado um link ATIVO, válido e com decisão vigente
Quando o alvo acessa /r/<token>
Então uma Captura é gravada com IP, horário e hash
E o alvo é redirecionado (302) ao destino

Dado um link PENDENTE ou vencido
Quando alguém acessa /r/<token>
Então a resposta é 404 e nenhuma Captura é criada
```

## Rastreabilidade de Código
| Arquivo | Função | Cobertura |
|---------|--------|-----------|
| `core/views.py:25` | `capturar` | 🟢 |
| `core/models.py:133` | `Link.pode_capturar` | 🟢 |
| `core/utils.py:50,74,92` | ip/porta, robô, geo | 🟢 |
