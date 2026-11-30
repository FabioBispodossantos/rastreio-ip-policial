# contas-acesso — Design Técnico

## Interface (rotas)
| Caminho | View | Função |
|---------|------|--------|
| `/painel/registrar/` | `registrar_conta` | solicitar conta |
| `/painel/senha/` | PasswordResetView | pedir recuperação |
| `/painel/senha/confirmar/<uidb64>/<token>/` | PasswordResetConfirmView | definir nova senha |

## Fluxo Autocadastro (`core/views.py:204`)
1. `RegistroForm` valida usuário, nome, e-mail (e domínio, se configurado), senha. 🟢
2. `save()` cria usuário `is_active=False`, `is_staff=False`, sem grupo. 🟢
3. Audita `solicitou_conta`; e-mail opcional aos admins. 🟢
4. Admin ativa manualmente em Usuários (is_active + is_staff + grupo). 🟢

## Fluxo Recuperação
Views padrão do Django; nome `admin_password_reset` exibe o link no login; backend de
e-mail `console` em dev, SMTP em produção. Só contas ativas recebem. 🟢

## Conta de dono (`criar_dono.py`)
Gera senha aleatória (16 chars, maiúscula/minúscula/dígito), valida com `validate_password`,
cria superusuário, grava credenciais em arquivo (git-ignored), idempotente. 🟢

## Decisões de Design
| Decisão | Evidência | Confiança |
|---------|-----------|-----------|
| Conta inativa por padrão | `core/forms.py` | 🟢 |
| Senha do dono não exibida em chat/terminal | `criar_dono.py` | 🟢 |

## Riscos e Lacunas
- 🟡 Sem SMTP configurado, a recuperação só funciona via console (dev).
