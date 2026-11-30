# C4 — Nível 1: Contexto

> Gerado pelo Architect.

```mermaid
C4Context
    title Sistema de Captura de IP — Contexto

    Person(agente, "Agente de Inteligência", "Cria casos e links")
    Person(chefe, "Chefe", "Aprova links, gera relatórios")
    Person(auditor, "Auditor", "Audita o uso")
    Person(alvo, "Alvo", "Acessa o link rastreador")

    System(sistema, "Sistema de Captura de IP", "Gera links, registra conexões, produz prova")

    System_Ext(registrobr, "registro.br / RDAP", "Titular do bloco IP")
    System_Ext(geolite, "MaxMind GeoLite2", "Geolocalização offline (local)")
    System_Ext(smtp, "Servidor SMTP", "E-mail de recuperação de senha")
    System_Ext(provedor, "Provedor de conexão", "Recebe a requisição judicial")

    Rel(agente, sistema, "Cria caso/link")
    Rel(chefe, sistema, "Aprova, gera relatório")
    Rel(auditor, sistema, "Consulta auditoria")
    Rel(alvo, sistema, "Acessa /r/<token>")
    Rel(sistema, registrobr, "Consulta titular (opcional)")
    Rel(sistema, geolite, "Geolocaliza IP (local)")
    Rel(sistema, smtp, "Envia e-mail")
    Rel(chefe, provedor, "Ofício com IP+porta+horário (fora do sistema)")
```
