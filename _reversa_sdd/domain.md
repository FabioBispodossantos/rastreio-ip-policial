# Domínio e Regras de Negócio — rastreio_ip

> Gerado pelo Detective (fase de interpretação). Regras de negócio e **regras
> legais** extraídas do código e da finalidade do sistema. Este é o núcleo que
> um agente de IA não pode violar ao evoluir o software.

## Contexto de domínio

Ferramenta investigativa lícita de inteligência policial. Gera links rastreadores
que, ao serem acessados por um alvo, registram dados de conexão (IP, porta, horário)
com valor probatório, para posterior requisição judicial ao provedor. Opera sob
procedimento formal, aprovação hierárquica e autorização judicial.

## Regras de negócio (RN)

| ID | Regra | Evidência | Conf. |
|----|-------|-----------|-------|
| RN-01 | Nenhum link captura sem estar vinculado a um Caso (procedimento formal). | `core/models.py:105` (FK obrigatória) | 🟢 |
| RN-02 | Link nasce PENDENTE e não captura nada até ser aprovado. | `core/models.py:109`, `core/views.py:33` | 🟢 |
| RN-03 | Quem cria um link não pode aprová-lo (segregação de funções). | `core/admin.py:118` | 🟢 |
| RN-04 | Com `EXIGIR_DECISAO_JUDICIAL`, o link só captura se o Caso tem decisão judicial vigente. | `core/models.py:133`, `:85` | 🟢 |
| RN-05 | Link vencido (validade expirada) para de capturar automaticamente. | `core/models.py:133` | 🟢 |
| RN-06 | Captura, consulta RDAP e auditoria são imutáveis: não há update nem delete. | `core/models.py:40,50` | 🟢 |
| RN-07 | Acessos de robôs de pré-visualização são marcados, para não confundir com o alvo. | `core/utils.py:74` | 🟢 |
| RN-08 | Cada agente vê apenas os próprios casos/capturas; chefe e auditor veem tudo. | `core/admin.py` (get_queryset) | 🟢 |
| RN-09 | Conta solicitada por autocadastro nasce inativa e sem perfil (não dá acesso). | `core/forms.py`, `core/views.py:204` | 🟢 |
| RN-10 | Toda ação sensível é auditada (login, criação, aprovação, relatório, RDAP). | `core/auditoria.py`, `core/sinais.py` | 🟢 |
| RN-11 | IP informado por proxy só é aceito se o proxy for confiável (anti-spoofing). | `core/utils.py:50` | 🟢 |
| RN-12 | Geolocalização é offline; o IP investigado não é enviado a serviços externos. | `core/utils.py:92` | 🟢 |
| RN-13 | A consulta RDAP (registro público) pode ser desligada em operação sensível. | `core/provedor.py:190` (`CONSULTA_RDAP_ATIVA`) | 🟢 |
| RN-14 | Relatório PDF tem seu próprio hash SHA-256 gravado na auditoria. | `core/views.py` (gerou_relatorio) | 🟢 |

## Fundamentação legal (regras legais — RL)

> Estas regras são a razão de ser das travas técnicas. Violá-las compromete a
> prova e pode gerar responsabilização. Confiança: finalidade declarada do sistema.

| ID | Regra legal | Norma | Trava técnica correspondente |
|----|-------------|-------|------------------------------|
| RL-01 | Sigilo de dados e intimidade. | CF art. 5º, X e XII | RN-01, RN-04 |
| RL-02 | Prova ilícita é inadmissível. | CF art. 5º, LVI; CPP art. 157 | RN-02, RN-03, RN-06 |
| RL-03 | Registros de conexão/acesso só são fornecidos mediante ordem judicial; identificação do assinante depende disso. | Lei 12.965/2014 (Marco Civil) arts. 10, 13, 15 e 22 | RN-04; bloco "requisição ao provedor" no relatório |
| RL-04 | Técnicas especiais de investigação / infiltração virtual exigem amparo. | Lei 12.850/2013 arts. 3º e 10-A a 10-D | RN-01, RN-04 |
| RL-05 | Cadeia de custódia da prova. | CPP arts. 158-A a 158-F | RN-06, RN-14, integridade SHA-256 |
| RL-06 | Tratamento de dados na segurança pública, com dever de proteção. | Lei 13.709/2018 (LGPD) art. 4º, III e §1º | RN-08, RN-12, hospedagem interna |
| RL-07 | Uso indevido/abuso é vedado. | CP arts. 147-A e 154-A; Lei 13.869/2019 | RN-03, RN-08, RN-10 |

## Limitações materiais do domínio (não são defeitos)

- Geolocalização por IP é aproximada (cidade/provedor), nunca endereço exato. 🟢
- VPN, Tor, proxy e iCloud Private Relay revelam o intermediário, não o alvo. 🟢
- Titular do bloco é o provedor, não o assinante — identificar a pessoa exige ordem judicial (RL-03). 🟢
- Sob CGNAT, a individualização depende de IP **＋ porta de origem ＋ horário com fuso**. 🟢

## Glossário

| Termo | Significado |
|-------|-------------|
| Captura | Registro de um acesso ao link (uma conexão). |
| Caso | Procedimento formal que autoriza e agrupa links. |
| RDAP | Protocolo que sucede o WHOIS; identifica o titular de um bloco IP. |
| Cadeia de custódia | Encadeamento por hash que prova que nenhum registro foi alterado. |
| CGNAT | Compartilhamento de um IP público por vários assinantes. |
