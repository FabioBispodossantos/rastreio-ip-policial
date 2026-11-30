# ADR-001 — Registros imutáveis encadeados por SHA-256

**Status:** Aceito 🟢 · **Evidência:** `core/models.py:30-55`, `core/utils.py:28`

## Contexto
A prova digital precisa resistir a contestação: é necessário demonstrar que
nenhum registro foi alterado ou apagado (cadeia de custódia, CPP arts. 158-A a 158-F).

## Decisão
Capturas, consultas RDAP e auditoria herdam `RegistroEncadeado`: cada registro guarda
`hash_registro = SHA256(hash_anterior + json_canônico(dados))`. `save()` bloqueia updates
e `delete()` é proibido. Um comando `verificar_integridade` recomputa a cadeia.

## Consequências
- (+) Adulteração direta no banco é detectável; prova robusta.
- (+) Independe de confiança no SGBD.
- (−) Correções exigem novo registro, não edição (apropriado para prova).
- Risco 🔴: não há assinatura temporal externa (carimbo de tempo). Ver `questions.md`.
