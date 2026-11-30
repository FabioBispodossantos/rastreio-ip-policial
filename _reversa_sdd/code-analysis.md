# Análise de Código — rastreio_ip

> Gerado pelo Archaeologist (fase de escavação). Algoritmos, fluxos de controle e
> estruturas de dados por módulo, ancorados no código. Confiança: 🟢 confirmado,
> 🟡 inferido, 🔴 lacuna.

## Visão macro do fluxo

```
Alvo clica no link  →  GET /r/<token>  →  capturar()  →  grava Captura (hash encadeado)
                                                      →  302 redirect para destino
Agente/Chefe        →  /painel/ (Django admin)  →  Caso → Link (pendente) → aprovação → ativo
Chefe               →  /relatorio/link/<pk>.pdf →  relatorio_pdf()  →  PDF + enriquecimento RDAP
```

## Módulo `captura`

**Função central:** `capturar(request, token)` — `core/views.py:25`. 🟢

Algoritmo:
1. Busca `Link` pelo token com `select_related("caso")`. 🟢
2. Se `None` ou `link.pode_capturar()` for falso → `Http404` **sem gravar nada**. 🟢 (`core/views.py:33`)
3. Extrai IP e porta (`extrair_ip_porta`), user-agent, cabeçalhos, geo e marca robô. 🟢
4. Cria `Captura` (que calcula o hash no `save`). 🟢
5. Retorna `302` para `link.destino` com `Referrer-Policy: no-referrer`. 🟢 (`core/views.py:51`)

Gate de captura — `Link.pode_capturar()` — `core/models.py:133`: exige `status == ATIVO`, dentro da validade e, se `EXIGIR_DECISAO_JUDICIAL`, caso com decisão vigente. 🟢

Decorador `@never_cache` impede cache do endpoint. 🟢

## Módulo `links`

**Modelo:** `Link` — `core/models.py:97`. Estados em `Status` (`core/models.py:98`): `PENDENTE`, `ATIVO`, `REJEITADO`, `ENCERRADO`. 🟢

Campos somente-leitura após criação: `token`, `status`, `criado_por`, `aprovado_por`, `aprovado_em` (editable=False). 🟢

**Aprovação:** ação de admin `aprovar()` — `core/admin.py:110`:
- exige permissão `aprovar_link` (`_pode_aprovar`, `core/admin.py:106`); 🟢
- **bloqueia autoaprovação**: `if link.criado_por_id == request.user.id` → recusa. 🟢 (`core/admin.py:118`)
- exige decisão vigente se `EXIGIR_DECISAO_JUDICIAL`. 🟢
- grava `aprovado_por`, `aprovado_em` e registra auditoria `aprovou_link`. 🟢

Após aprovado, campos do link ficam travados (`get_readonly_fields`, `core/admin.py`). 🟢

## Módulo `casos`

**Modelo:** `Caso` — `core/models.py:58`. Guarda procedimento, unidade, responsável e os dados da decisão judicial (número, vara, validade, PDF). 🟢

`autorizacao_vigente()` — `core/models.py:85`: retorna verdadeiro só se há `decisao_numero` e a validade não expirou. 🟢 É a trava legal consumida por `Link.pode_capturar()` e pela aprovação.

Isolamento por responsável: `CasoAdmin.get_queryset` filtra por `responsavel=request.user` salvo quem tem `ver_todos_casos`. 🟢

## Módulo `provedor-rdap`

**Entrada:** `consultar_rdap(ip, pais_iso)` — `core/provedor.py:38`. 🟢
1. Rejeita IP não-global (privado/reservado). 🟢
2. Monta fontes: registro.br para BR, depois rdap.org (fallback para RIR regional). 🟢
3. Baixa (`_baixar`, `core/provedor.py:29`), valida `objectClassName == "ip network"`, extrai via `extrair()`. 🟢
4. Guarda resposta bruta + `hash_resposta` (SHA-256 do corpo). 🟢

**Extração:** `extrair(d)` — `core/provedor.py:136`: percorre entidades RDAP (vCard), identifica `registrant` (titular, CNPJ), contatos de abuso, bloco (`_bloco`), ASN (`_asn`). 🟢

**Persistência/cache:** `enriquecer(captura, ...)` — `core/provedor.py:190`: reaproveita consulta bem-sucedida do mesmo IP nos últimos `RDAP_CACHE_DIAS` (30) dias; registra auditoria `consultou_rdap`. 🟢

## Módulo `integridade-auditoria`

**Base imutável:** `RegistroEncadeado` (abstrata) — `core/models.py:30`. 🟢
- `save()` (`core/models.py:40`): em registro novo, trava com `select_for_update`, lê o último hash, calcula o próprio (`calcular_hash(anterior, dados)`) e grava; **bloqueia update** (`if self.pk is not None → PermissionDenied`). 🟢
- `delete()` (`core/models.py:50`): sempre `PermissionDenied`. 🟢
- `integro()` (`core/models.py:53`): recomputa e compara. 🟢

Herdeiros encadeados: `Captura` (`core/models.py:143`), `ConsultaProvedor` (`core/models.py:176`), `Auditoria`. 🟢

**Hash:** `calcular_hash(hash_anterior, dados)` — `core/utils.py:28`: SHA-256 de `hash_anterior + json_canônico(dados)`. `canonico()` usa `sort_keys` e separadores fixos (determinístico). 🟢

**Auditoria:** `registrar(...)` — `core/auditoria.py`: grava linha imutável. Sinais de login/logout/falha em `core/sinais.py`. 🟢

**Verificação:** comando `verificar_integridade` percorre as três cadeias e aponta elo quebrado ou conteúdo alterado; sai com código 1 em falha. 🟢

## Módulo `contas-acesso`

**Autocadastro:** `registrar_conta(request)` — `core/views.py:204` + `RegistroForm` (`core/forms.py`): cria usuário com `is_active=False`, `is_staff=False`, sem grupo; registra auditoria `solicitou_conta`; e-mail opcional aos admins. 🟢

**Recuperação de senha:** views padrão do Django (`config/urls.py:21-30`), nome `admin_password_reset` faz o link aparecer no login. Só atinge contas ativas. 🟢

**Perfis:** comando `criar_perfis` cria grupos Agente/Chefe/Auditor com permissões. 🟢

**Dono:** comando `criar_dono` cria superusuário com senha forte gerada e validada por `validate_password`. 🟢

## Módulo `relatorio`

**Função:** `relatorio_pdf(request, pk)` — `core/views.py:65`. 🟢
- exige login + permissão `gerar_relatorio` (`core/views.py:63`); 🟢
- se `RDAP_NO_RELATORIO`, enriquece capturas humanas pendentes; 🟢
- monta PDF (ReportLab): tabela de capturas, bloco "Dados para requisição ao provedor" (IP+porta+horário), verificação de integridade e hash do conjunto; 🟢
- grava auditoria `gerou_relatorio` com o hash SHA-256 do PDF. 🟢

## Lacunas de escavação

- 🔴 Não há rate limiting no endpoint `/r/<token>` (proteção contra varredura de tokens). Ver `questions.md`.
- 🟡 Porta de origem depende de `X-Real-Port` repassado pelo Nginx; no runserver vem vazia.
