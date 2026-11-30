# Dicionário de Dados — rastreio_ip

> Gerado pelo Archaeologist. Fonte: `core/models.py`, migrations. Confiança 🟢.

## Caso (`core/models.py:58`)

| Campo | Tipo | Regras | Conf. |
|-------|------|--------|-------|
| numero_procedimento | CharField(80) | único, obrigatório | 🟢 |
| tipo | Choice | IP / RIF / OM / OUTRO (default RIF) | 🟢 |
| unidade | CharField(120) | obrigatório | 🟢 |
| descricao | TextField | opcional | 🟢 |
| responsavel | FK User (PROTECT) | dono do caso; isola visibilidade | 🟢 |
| decisao_numero | CharField(80) | nº da decisão judicial | 🟢 |
| decisao_vara | CharField(160) | juízo/vara | 🟢 |
| decisao_validade | DateField | null ok; expira a autorização | 🟢 |
| decisao_arquivo | FileField | PDF da decisão, opcional | 🟢 |
| criado_em | DateTime (auto) | — | 🟢 |

## Link (`core/models.py:97`)

| Campo | Tipo | Regras | Conf. |
|-------|------|--------|-------|
| token | CharField(32) | único, aleatório (`secrets.token_urlsafe(12)`), editable=False | 🟢 |
| caso | FK Caso (PROTECT) | obrigatório | 🟢 |
| destino | URLField | para onde redireciona | 🟢 |
| finalidade | TextField | justificativa | 🟢 |
| validade | DateTime | link expira | 🟢 |
| status | Choice | PENDENTE/ATIVO/REJEITADO/ENCERRADO, editable=False | 🟢 |
| criado_por | FK User (PROTECT) | editable=False | 🟢 |
| aprovado_por | FK User (PROTECT) | editable=False; ≠ criado_por | 🟢 |
| aprovado_em | DateTime | editable=False | 🟢 |

## Captura (`core/models.py:143`, herda RegistroEncadeado)

| Campo | Tipo | Regras | Conf. |
|-------|------|--------|-------|
| hash_anterior | CharField(64) | elo anterior da cadeia | 🟢 |
| hash_registro | CharField(64) | único, SHA-256 do registro | 🟢 |
| link | FK Link (PROTECT) | — | 🟢 |
| data_hora_utc | DateTime | default now (UTC) | 🟢 |
| ip | GenericIPAddressField | IPv4/IPv6 | 🟢 |
| porta_origem | PositiveInteger | null se não capturada | 🟢 |
| metodo | CharField(10) | GET/HEAD... | 🟢 |
| caminho | CharField(500) | path acessado | 🟢 |
| user_agent | TextField | — | 🟢 |
| cabecalhos | JSONField | headers (sem cookie/autorização) | 🟢 |
| geo | JSONField | cidade/estado/país/ASN/provedor | 🟢 |
| provavel_robo | Boolean | pré-visualização de bot | 🟢 |

## ConsultaProvedor (`core/models.py:176`, herda RegistroEncadeado)

| Campo | Tipo | Regras | Conf. |
|-------|------|--------|-------|
| captura | FK Captura (PROTECT) | — | 🟢 |
| sucesso | Boolean | consulta deu certo? | 🟢 |
| erro | TextField | mensagem de falha | 🟢 |
| fonte_url | CharField(500) | registro.br / rdap.org / reaproveitada | 🟢 |
| bloco, nome_rede, pais, asn | Char | dados do bloco IP | 🟢 |
| titular_nome, titular_documento, titular_handle | Char | razão social, CNPJ | 🟢 |
| representante_legal, endereco, email_abuso | Char | contato | 🟢 |
| registro_em, alterado_em | Char | datas do bloco | 🟢 |
| resposta_bruta | JSONField | resposta RDAP original | 🟢 |
| hash_resposta | CharField(64) | SHA-256 do corpo RDAP | 🟢 |

## Auditoria (herda RegistroEncadeado)

| Campo | Tipo | Regras | Conf. |
|-------|------|--------|-------|
| data_hora_utc | DateTime | — | 🟢 |
| usuario | CharField(150) | quem agiu | 🟢 |
| acao | CharField(60) | login, criou, aprovou_link, gerou_relatorio, consultou_rdap, solicitou_conta... | 🟢 |
| objeto | CharField(200) | alvo da ação | 🟢 |
| detalhes | JSONField | contexto (ex.: hash_pdf) | 🟢 |
| ip_agente | CharField(64) | IP:porta do agente | 🟢 |

## Invariantes de integridade

- Toda `Captura`, `ConsultaProvedor` e `Auditoria` é **append-only**: nenhum update ou delete via ORM. 🟢 (`core/models.py:40,50`)
- `hash_registro[n] = SHA256(hash_registro[n-1] + json_canônico(dados[n]))`. 🟢
- Integridade verificável a qualquer momento por `verificar_integridade`. 🟢
