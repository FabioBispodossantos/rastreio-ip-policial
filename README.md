# Sistema de Captura de IP — Uso Policial Restrito

Gera links rastreáveis vinculados a um **procedimento formal**, que só capturam depois de
**aprovados por um superior** e (opcionalmente) com **decisão judicial vigente**. Cada acesso
registra IP, **porta lógica de origem**, data/hora UTC, user-agent e cabeçalhos, com
geolocalização **offline**. Capturas e auditoria são **encadeadas por hash SHA-256**
(imutáveis), e o relatório em PDF sai pronto para juntar aos autos e requisitar ao provedor.

> ⚠️ **Aviso de uso responsável.** Este software é um projeto de pesquisa e apoio à
> atividade de inteligência policial. Capturar IP de terceiros sem base legal pode
> configurar crime (CP, arts. 147-A e 154-A) e viola a CF, art. 5º, X e XII. O uso
> operacional pressupõe procedimento formal, aprovação hierárquica e, quando cabível,
> autorização judicial, travas que o próprio sistema impõe. Não use para fins pessoais.

---

## 1. Instalação no Windows (passo a passo)

Pré-requisito: **Python 3.11+** instalado (marque "Add Python to PATH" no instalador).

Abra o **PowerShell** na pasta do projeto (`rastreio_ip`) e rode:

```powershell
# 1) Criar e ativar o ambiente virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1
# Se der erro de política de execução:
#   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

# 2) Instalar dependências
pip install -r requirements.txt

# 3) Configuração
copy .env.exemplo .env
python -c "import secrets; print(secrets.token_urlsafe(50))"
#   -> cole o resultado em SECRET_KEY dentro do .env (abra com o VS Code)

# 4) Banco de dados
python manage.py migrate

# 5) Perfis (Agente, Chefe, Auditor)
python manage.py criar_perfis

# 6) Seu usuário administrador
python manage.py createsuperuser

# 7) Testes automáticos (devem dar OK)
python manage.py test core

# 8) Subir o servidor
python manage.py runserver
```

Painel: **http://127.0.0.1:8000/painel/**

## 2. Fluxo de uso

1. **Usuários** → crie um agente e um chefe, marque **"Membro da equipe"** e coloque cada um
   no grupo certo (Agente / Chefe / Auditor).
2. **Agente → Casos → Adicionar**: nº do procedimento, unidade, e dados da decisão judicial
   (nº, juízo, validade, PDF).
3. **Agente → Links → Adicionar**: caso, URL de destino (para onde a pessoa vai depois do clique),
   finalidade e validade. O link nasce **Pendente** e **não captura nada**.
4. **Chefe → Links** → selecione → ação **"Aprovar e ativar"**. Regras aplicadas:
   - quem criou **não pode aprovar** o próprio link;
   - sem decisão judicial vigente, não ativa (se `EXIGIR_DECISAO_JUDICIAL=True`).
5. O endereço `http://.../r/<token>` aparece na lista. Cada acesso é registrado e a pessoa é
   redirecionada ao destino.
6. **Capturas**: veja IP, porta, cidade, provedor, e a marcação **"provável robô"**
   (pré-visualização do WhatsApp/Telegram/e-mail, que abre o link antes da pessoa).
7. **Links → coluna "PDF"**: gera o relatório com tabela, bloco **"Dados para requisição ao
   provedor"** e hashes. O hash do PDF fica gravado na auditoria.
8. **Encerre** o link quando terminar (ação "Encerrar"). Nada é apagado; o sistema não permite
   exclusão.

## 3. Integridade (cadeia de custódia)

```powershell
python manage.py verificar_integridade
```
Recalcula toda a cadeia de hashes. Se alguém alterar ou apagar um registro direto no banco,
o comando aponta o id e o tipo do problema. Rode periodicamente e antes de exportar provas.

## 4. Geolocalização offline (opcional, recomendado)

1. Crie conta gratuita em maxmind.com → baixe **GeoLite2-City** e **GeoLite2-ASN** (.mmdb).
2. Coloque os arquivos na pasta `geoip/`.
3. Reinicie o servidor. Nenhum IP investigado é enviado a serviços externos.

A geolocalização por IP é **aproximada** (cidade/provedor). Para identificar o titular, é
necessário requisitar ao provedor, com ordem judicial, informando **IP + porta + data/hora com
fuso** (Marco Civil, arts. 10, 13, 15 e 22).

## 5. Titular do IP (RDAP / registro.br)

O sistema descobre **quem é o dono do bloco IP** (o provedor a quem a requisição será
dirigida): razão social, **CNPJ**, representante legal, bloco, ASN, endereço e e-mail de abuso.

- **IPs brasileiros:** consulta direta ao **NIC.br** (`rdap.registro.br`), fonte oficial.
- **Outros países:** `rdap.org`, que redireciona ao registro regional (LACNIC, ARIN, RIPE...).
- A resposta original é guardada **integralmente**, com **SHA-256**, num registro encadeado
  (não pode ser alterado). Consultas do mesmo IP nos últimos 30 dias são reaproveitadas.

Formas de usar:

| Onde | Como |
|---|---|
| Painel | **Capturas** → selecione → ação **"Consultar titular do IP"** |
| Relatório PDF | automático: consulta as capturas humanas ainda sem titular |
| Terminal (lote) | `python manage.py enriquecer_capturas` (pode ir no Agendador de Tarefas) |
| Terminal (avulso) | `python manage.py consultar_ip 200.160.2.3` (ou `--json`) — não grava nada |

> **Sigilo:** a consulta RDAP envia o IP a um registro público da internet (NIC.br/RIR).
> O risco é baixo, mas em operações sensíveis desligue com `CONSULTA_RDAP_ATIVA=False`
> e consulte manualmente depois.
>
> O titular do **bloco** é o provedor, **não** o assinante. A identificação do assinante
> continua dependendo de **ordem judicial** dirigida a esse provedor (Marco Civil, arts. 10 e 22).

## 6. Contas de acesso: autocadastro e recuperação de senha

**Solicitar conta (autocadastro).** Na tela de login há o link **"Solicitar acesso"**. Quem
preenche o formulário (usuário, nome, e-mail, matrícula e senha) tem a conta criada
**INATIVA e sem perfil** — ela não dá acesso a nada até ser aprovada. Isso é proposital:
num sistema policial, cadastro aberto não pode liberar acesso sozinho.

Para **aprovar** uma conta: painel → **Usuários** → abra o usuário → marque **"Ativo"** e
**"Membro da equipe"**, adicione ao grupo certo (Agente/Chefe/Auditor) e salve. Cada
solicitação fica registrada na Auditoria (ação `solicitou_conta`).

- Desligar o autocadastro: `PERMITIR_AUTOCADASTRO=False` no `.env`.
- Exigir e-mail institucional: `DOMINIOS_EMAIL_PERMITIDOS=pcdf.gov.br,seape.df.gov.br`.

**Recuperação de senha.** Link **"Esqueceu sua senha?"** na tela de login. O usuário informa
o e-mail e recebe um link com token para definir uma nova senha (fluxo padrão do Django).
Só funciona para contas **ativas** e com e-mail cadastrado.

- Requer e-mail configurado. O padrão `console` **imprime o e-mail no terminal** (ótimo para
  testar: copie o link que aparece na janela do servidor).
- Em produção, configure o SMTP do órgão no `.env` (`EMAIL_BACKEND=...smtp...`, `EMAIL_HOST`
  etc.). Sem SMTP, o link de redefinição não chega ao usuário por e-mail.

## 7. Ativar 2FA (TOTP)

1. No `.env`: `EXIGIR_2FA=True` e rode `python manage.py migrate`.
2. Antes de ligar, crie para cada usuário um dispositivo em **OTP_TOTP → TOTP devices**
   (o painel mostra o QR Code para o Google Authenticator/Microsoft Authenticator).
3. A partir daí o login pede o código de 6 dígitos.

## 8. Produção (servidor do órgão)

- Linux + **PostgreSQL** + **Gunicorn** + **Nginx** com HTTPS (veja `deploy/nginx_exemplo.conf`).
- `.env`: `DEBUG=False`, `ALLOWED_HOSTS`, `URL_BASE_CAPTURA=https://...`,
  `PROXIES_CONFIAVEIS=127.0.0.1`, `CSRF_TRUSTED_ORIGINS`, `EXIGIR_2FA=True`.
- Sincronize o relógio por **NTP** (o horário é o dado mais crítico no pedido ao provedor).
- Restrinja `/painel/` e `/relatorio/` à rede interna.
- Faça backup do banco e copie o log do Nginx (redundância da porta de origem).

**Observação:** no `runserver` local a porta de origem pode aparecer como "não informada".
Em produção, atrás do Nginx configurado, ela é capturada.

## 9. Fundamentação jurídica (resumo)

| Tema | Norma |
|---|---|
| Inviolabilidade da intimidade e sigilo de dados | CF, art. 5º, X e XII |
| Prova ilícita | CF, art. 5º, LVI; CPP, art. 157 |
| Guarda e fornecimento de registros de conexão/acesso mediante ordem judicial | Lei 12.965/2014, arts. 10, 13, 15 e 22 |
| Infiltração virtual / técnicas especiais de investigação | Lei 12.850/2013, arts. 3º e 10-A a 10-D |
| Cadeia de custódia | CPP, arts. 158-A a 158-F |
| LGPD na segurança pública (exclusão com dever de proteção) | Lei 13.709/2018, art. 4º, III e §1º |
| Uso indevido / abuso | CP, arts. 147-A e 154-A; Lei 13.869/2019 |

> Antes do uso real: validar com a **assessoria jurídica** e editar um **POP** (procedimento
> operacional padrão) definindo hipóteses de uso, autoridade que aprova, prazo de retenção e
> descarte.

## Estrutura

```
rastreio_ip/
├── config/            settings, urls, wsgi
├── core/
│   ├── models.py      Caso, Link, Captura, ConsultaProvedor, Auditoria (as 3 últimas encadeadas)
│   ├── provedor.py    consulta RDAP (registro.br / RIRs) e extração do titular
│   ├── views.py       endpoint /r/<token>, relatório PDF e autocadastro
│   ├── forms.py       formulário de solicitação de conta
│   ├── admin.py       painel, aprovação, permissões por perfil
│   ├── utils.py       hash, IP/porta, detecção de robô, GeoIP offline
│   ├── auditoria.py   registro de auditoria
│   ├── sinais.py      auditoria de login/logout/falhas
│   ├── context_processors.py  flags para os templates (ex.: autocadastro)
│   ├── tests.py       28 testes automáticos
│   └── management/commands/  criar_perfis, verificar_integridade,
│                              enriquecer_capturas, consultar_ip,
│                              criar_dados_teste, criar_link_teste
├── templates/         login, cadastro e e-mail de recuperação de senha
├── deploy/nginx_exemplo.conf
├── geoip/             (coloque aqui os .mmdb)
├── requirements.txt
└── .env.exemplo
```
