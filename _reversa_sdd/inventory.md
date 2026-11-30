# Inventário — Sistema de Captura de IP (rastreio_ip)

> Gerado pelo Scout (fase de reconhecimento). Mapa de superfície do sistema.

## Identificação

| Item | Valor |
|------|-------|
| Projeto | rastreio_ip (Sistema de Captura de IP — Uso Policial Restrito) |
| Destino | Agência de Inteligência — Diretoria de Inteligência, Polícia Penal do DF |
| Linguagem principal | Python 🟢 |
| Framework | Django 5.x 🟢 |
| Banco | SQLite (dev) / PostgreSQL (produção) 🟢 |
| Servidor | Gunicorn + Nginx (produção) 🟢 |
| Testes | 28 testes automáticos (Django TestCase) 🟢 |

## Árvore de diretórios (resumida)

```
rastreio_ip/
├── config/                 # settings, urls, wsgi
│   ├── settings.py         # configuração central + flags de governança
│   ├── urls.py             # roteamento (captura, relatório, senha, cadastro, painel)
│   └── wsgi.py
├── core/                   # app de domínio
│   ├── models.py           # Caso, Link, Captura, ConsultaProvedor, Auditoria
│   ├── views.py            # /r/<token>, relatório PDF, autocadastro
│   ├── admin.py            # painel, aprovação, permissões por perfil
│   ├── forms.py            # formulário de solicitação de conta
│   ├── utils.py            # hash, IP/porta, detecção de robô, GeoIP offline
│   ├── provedor.py         # consulta RDAP (registro.br / RIRs)
│   ├── auditoria.py        # registro de auditoria
│   ├── sinais.py           # auditoria de login/logout/falhas
│   ├── context_processors.py
│   ├── tests.py            # 28 testes
│   ├── migrations/         # 0001_initial, 0002_consultaprovedor
│   └── management/commands/  # criar_perfis, criar_dono, verificar_integridade,
│                             # enriquecer_capturas, consultar_ip,
│                             # criar_dados_teste, criar_link_teste
├── templates/              # login, cadastro, recuperação de senha, base_site
├── deploy/nginx_exemplo.conf
├── geoip/                  # bases GeoLite2 (.mmdb, não versionadas)
├── requirements.txt
└── .env.exemplo
```

## Módulos de domínio identificados

| Módulo (unit) | Responsabilidade | Fonte principal |
|---------------|------------------|-----------------|
| `captura` | Registrar conexões no endpoint `/r/<token>` e redirecionar | `core/views.py:25`, `core/models.py:143` |
| `links` | Ciclo de vida do link rastreador (pendente→ativo→encerrado) e aprovação | `core/models.py:97`, `core/admin.py:110` |
| `casos` | Procedimento formal + decisão judicial que autoriza a captura | `core/models.py:58` |
| `provedor-rdap` | Identificar o titular do bloco IP (registro.br / RIRs) | `core/provedor.py:38` |
| `integridade-auditoria` | Cadeia de hashes SHA-256 imutável e trilha de auditoria | `core/models.py:30`, `core/auditoria.py` |
| `contas-acesso` | Perfis, autocadastro com aprovação, recuperação de senha, dono | `core/forms.py`, `core/views.py:204` |
| `relatorio` | Relatório PDF para os autos e requisição ao provedor | `core/views.py:65` |

## Pontos de entrada

| Caminho | Tipo |
|---------|------|
| `manage.py` | CLI Django 🟢 |
| `config/wsgi.py` | Entrada WSGI (produção) 🟢 |
| `config/urls.py` | Roteamento HTTP 🟢 |
| `/r/<token>` | Endpoint público de captura 🟢 |
| `/painel/` | Painel administrativo (Django admin customizado) 🟢 |

## Integrações externas

| Integração | Natureza | Confiança |
|------------|----------|-----------|
| registro.br / RDAP (RIRs) | HTTP saída, identificação de titular de IP | 🟢 |
| MaxMind GeoLite2 | Base local offline (.mmdb) | 🟢 |
| SMTP | Envio de e-mail de recuperação de senha | 🟢 |

## Observações de reconhecimento

- Projeto monolítico Django, app único `core` com separação clara de responsabilidades. 🟢
- Sem CI/CD nem Docker no repositório. 🟡 (candidato a melhoria; ver `questions.md`)
- Cobertura de testes concentrada em `core/tests.py` (28 testes), sem medição de % formal. 🟡
