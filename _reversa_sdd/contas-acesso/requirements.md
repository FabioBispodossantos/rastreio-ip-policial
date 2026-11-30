# contas-acesso

## Visão Geral
Gestão de acesso: perfis (Agente/Chefe/Auditor), conta de dono, autocadastro com
aprovação e recuperação de senha.

## Responsabilidades
- Criar grupos e permissões.
- Permitir solicitação de conta (inativa até aprovação).
- Oferecer recuperação de senha por e-mail com token.
- Criar a conta de dono (superusuário) com senha forte.

## Regras de Negócio
- Autocadastro cria conta inativa, sem perfil (RN-09). 🟢
- Recuperação só atinge contas ativas. 🟢
- Senha segue validadores (mín. 12, não comum, não numérica). 🟢
- Domínio de e-mail pode ser restringido. 🟢

## Requisitos Funcionais
| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Solicitar conta (inativa) | Must | usuário `is_active=False`, sem grupo |
| RF-02 | Recuperar senha por e-mail | Must | e-mail com link de token p/ conta ativa |
| RF-03 | Restringir domínio de e-mail | Could | e-mail fora do domínio é barrado |
| RF-04 | Criar dono com senha forte validada | Must | superusuário criado, senha válida |
| RF-05 | Auditar solicitação de conta | Should | ação `solicitou_conta` registrada |

## Critérios de Aceitação
```gherkin
Dado o formulário de autocadastro preenchido
Quando submeto
Então a conta nasce inativa e não loga até aprovação

Dada uma conta ativa com e-mail
Quando peço recuperação
Então recebo um e-mail com link de redefinição
```

## Rastreabilidade de Código
| Arquivo | Símbolo | Cobertura |
|---------|---------|-----------|
| `core/forms.py` | `RegistroForm` | 🟢 |
| `core/views.py:204` | `registrar_conta` | 🟢 |
| `config/urls.py:21-33` | reset + registrar | 🟢 |
| `core/management/commands/criar_dono.py` | dono | 🟢 |
| `core/management/commands/criar_perfis.py` | perfis | 🟢 |
