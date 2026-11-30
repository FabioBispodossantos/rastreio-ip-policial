# Dependências — rastreio_ip

> Gerado pelo Scout. Fonte: `requirements.txt`. Confiança 🟢 (lido do arquivo).

## Produção / runtime

| Pacote | Versão declarada | Papel no sistema |
|--------|------------------|------------------|
| Django | >=5.0,<7.0 | Framework web, ORM, admin (painel), auth |
| reportlab | >=4.0 | Geração do relatório PDF (`core/views.py:65`) |
| geoip2 | >=4.7 | Geolocalização offline via GeoLite2 (`core/utils.py:92`) |
| python-dotenv | >=1.0 | Carga de `.env` em `config/settings.py` |
| tzdata | >=2024.1 | Fusos (UTC ↔ America/Sao_Paulo) |
| django-otp | >=1.3 | 2FA TOTP opcional (ativado por `EXIGIR_2FA`) |
| qrcode | >=7.4 | QR Code para configurar o TOTP |

## Produção (comentadas, Linux)

| Pacote | Papel |
|--------|-------|
| psycopg[binary] | Driver PostgreSQL |
| gunicorn | Servidor WSGI de produção |

## Padrão (standard library) relevante

| Módulo | Uso |
|--------|-----|
| `hashlib` | SHA-256 da cadeia de custódia (`core/utils.py:28`) |
| `urllib.request` | Consulta RDAP (`core/provedor.py:29`) |
| `ipaddress` | Validação e classificação de IP (`core/utils.py`) |
| `secrets` | Token de link e senha forte do dono (`core/models.py:23`, `criar_dono.py`) |
| `zoneinfo` | Conversão de fuso no relatório (`core/views.py`) |

## Rede de saída exigida

- **registro.br** (`https://rdap.registro.br/ip/`) e **rdap.org** — identificação de titular de IP. Pode ser desligada (`CONSULTA_RDAP_ATIVA=False`). 🟢
- **SMTP** do órgão — recuperação de senha (padrão `console` em dev). 🟢
- Bases **GeoLite2** não fazem rede: consulta é local. 🟢

## Riscos de dependência

- 🟡 `geoip2` depende das bases `.mmdb` (não versionadas); sem elas o sistema funciona, mas sem geolocalização.
- 🟡 Faixa ampla de versão do Django (`>=5.0,<7.0`): recomendável fixar a versão em produção para reprodutibilidade.
