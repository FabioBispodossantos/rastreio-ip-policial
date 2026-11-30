# ADR-004 — Aprovação por dois atores + decisão judicial

**Status:** Aceito 🟢 · **Evidência:** `core/admin.py:110-145`, `core/models.py:85,133`

## Contexto
Captura de dados de terceiro sem controle pode configurar abuso (CP art. 147-A/154-A)
e gerar prova ilícita (CF art. 5º LVI).

## Decisão
Link nasce PENDENTE e só captura após aprovação de um superior; quem criou não pode
aprovar (segregação de funções). Com `EXIGIR_DECISAO_JUDICIAL`, a captura exige decisão
judicial vigente no caso.

## Consequências
- (+) Controle hierárquico e barreira contra uso pessoal.
- (+) Alinhamento com Marco Civil (arts. 10, 22) e Lei 12.850 (art. 10-A).
- (−) Fluxo exige duas pessoas — intencional.
