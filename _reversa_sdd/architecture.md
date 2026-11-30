# Arquitetura — rastreio_ip

> Gerado pelo Architect (fase de interpretação). Síntese arquitetural do sistema.

## Estilo

Monólito Django (MVT) com app único `core` e um projeto `config`. Separação por
responsabilidade de domínio dentro do app. Persistência relacional (SQLite em dev,
PostgreSQL em produção). Sem serviços externos obrigatórios além de SMTP e, opcional,
RDAP. Front-end servido pelo Django admin customizado.

## Componentes e responsabilidades

| Componente | Arquivo | Responsabilidade |
|------------|---------|------------------|
| Roteador | `config/urls.py` | Mapa de URLs: captura, relatório, senha, cadastro, painel |
| Endpoint de captura | `core/views.py:25` | Registrar conexão e redirecionar |
| Relatório | `core/views.py:65` | PDF probatório |
| Autocadastro | `core/views.py:204` | Solicitação de conta |
| Modelos | `core/models.py` | Caso, Link, Captura, ConsultaProvedor, Auditoria |
| Integridade | `core/models.py:30`, `core/utils.py:28` | Cadeia SHA-256 |
| RDAP | `core/provedor.py` | Titular do bloco IP |
| Utilidades | `core/utils.py` | IP/porta, robô, GeoIP offline |
| Auditoria | `core/auditoria.py`, `core/sinais.py` | Trilha imutável |
| Painel | `core/admin.py` | CRUD, aprovação, permissões |
| Comandos | `core/management/commands/` | perfis, dono, integridade, enriquecer, consultar_ip |

## Camadas

```
Apresentação :  templates/ + Django admin (painel)
Aplicação    :  views.py (capturar, relatorio_pdf, registrar_conta), admin actions
Domínio      :  models.py (regras em pode_capturar, autorizacao_vigente, RegistroEncadeado)
Serviços     :  provedor.py (RDAP), utils.py (hash, geo, ip)
Persistência :  ORM Django → SQLite/PostgreSQL
```

## Requisitos não funcionais (inferidos)

| Tipo | Requisito | Evidência | Conf. |
|------|-----------|-----------|-------|
| Segurança | IP de proxy só aceito se confiável | `core/utils.py:50` | 🟢 |
| Segurança | Painel/relatório restritos à rede interna | `deploy/nginx_exemplo.conf` | 🟢 |
| Segurança | HTTPS, cookies seguros, HSTS em produção | `config/settings.py` | 🟢 |
| Privacidade | GeoIP offline | `core/utils.py:92` | 🟢 |
| Integridade | Append-only + verificação de cadeia | `core/models.py:40` | 🟢 |
| Confiabilidade | Falha de RDAP não quebra o relatório | `core/provedor.py:190` | 🟢 |
| Precisão temporal | Horário UTC + fuso; NTP recomendado | `core/views.py`, README | 🟡 |

## Mapa de integrações

| Integração | Direção | Protocolo | Desligável |
|------------|---------|-----------|------------|
| registro.br / RDAP | saída | HTTPS/JSON | sim (`CONSULTA_RDAP_ATIVA`) |
| GeoLite2 | local | arquivo .mmdb | n/a |
| SMTP | saída | SMTP | sim (backend console) |
| Nginx | entrada | HTTP/HTTPS + X-Real-IP/Port | produção |
