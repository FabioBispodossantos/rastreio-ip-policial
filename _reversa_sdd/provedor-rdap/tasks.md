# provedor-rdap — Tarefas de Implementação

## Pré-requisitos
- [ ] Rede de saída liberada para registro.br/rdap.org (ou consulta desligada).

## Tarefas
- [ ] T-01, Consulta RDAP com fontes BR + fallback
  - Origem: `core/provedor.py:38-72`
  - Confiança: 🟢
- [ ] T-02, Extração do titular (vCard/CNPJ/abuso/bloco/ASN)
  - Origem: `core/provedor.py:136-170`
  - Confiança: 🟢
- [ ] T-03, Persistir com hash e cache de 30 dias
  - Origem: `core/provedor.py:190`
  - Confiança: 🟢
- [ ] T-04, Registrar falha sem interromper o fluxo
  - Origem: `core/provedor.py` (bloco except)
  - Confiança: 🟢

## Tarefas de Teste
- [ ] TT-01, Extração no formato registro.br (`RdapTeste`).
- [ ] TT-02, Fallback para rdap.org quando registro.br falha.
- [ ] TT-03, IP privado não consulta.

## Ordem Sugerida
1. T-01 → T-02 → T-03 → T-04.

## Lacunas Pendentes (🔴)
- Mapear variações de vCard dos RIRs estrangeiros se houver alvos internacionais.
