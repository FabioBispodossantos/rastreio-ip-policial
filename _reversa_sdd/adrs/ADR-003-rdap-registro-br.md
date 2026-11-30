# ADR-003 — Identificação de titular via RDAP/registro.br

**Status:** Aceito 🟢 · **Evidência:** `core/provedor.py:38-200`

## Contexto
É preciso saber a quem dirigir a requisição judicial: o provedor dono do bloco IP.

## Decisão
Consultar o titular por RDAP (sucessor do WHOIS, JSON): registro.br (NIC.br) para IPs
brasileiros e rdap.org (encaminha ao RIR) para os demais. Guardar a resposta bruta com
SHA-256 e reaproveitar consultas do mesmo IP por 30 dias. Desligável por configuração.

## Consequências
- (+) Dados oficiais (razão social, CNPJ, contato de abuso) para o ofício.
- (+) Resposta preservada com hash (valor probatório).
- (−) Envia o IP a um registro público — mitigado pelo desligamento opcional.
- Nota: identifica o provedor, não o assinante (depende de ordem judicial).
