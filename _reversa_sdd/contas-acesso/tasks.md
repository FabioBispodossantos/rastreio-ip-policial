# contas-acesso — Tarefas de Implementação

## Pré-requisitos
- [ ] `criar_perfis` executado; e-mail configurado (console em dev).

## Tarefas
- [ ] T-01, Formulário e view de autocadastro (conta inativa)
  - Origem: `core/forms.py`, `core/views.py:204`
  - Confiança: 🟢
- [ ] T-02, Rotas de recuperação de senha + link no login
  - Origem: `config/urls.py:21-30`, `templates/admin/login.html`
  - Confiança: 🟢
- [ ] T-03, Comando criar_dono com senha forte validada
  - Origem: `core/management/commands/criar_dono.py`
  - Confiança: 🟢
- [ ] T-04, Restrição opcional de domínio de e-mail
  - Origem: `core/forms.py` (clean_email)
  - Confiança: 🟢

## Tarefas de Teste
- [ ] TT-01, Cadastro cria conta inativa (`ContaESenhaTeste`).
- [ ] TT-02, Inativo não recebe e-mail de reset.
- [ ] TT-03, Domínio restrito barra e-mail externo.

## Ordem Sugerida
1. T-01 → T-02 → T-03 → T-04.

## Lacunas Pendentes (🔴)
- Documentar/parametrizar SMTP institucional para produção.
