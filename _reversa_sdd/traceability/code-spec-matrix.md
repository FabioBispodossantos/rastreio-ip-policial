# Matriz de Rastreabilidade Código ↔ Spec

> Gerado pelo Writer. Para cada arquivo do legado, qual unit o cobre.
> 🟢 coberto · 🟡 parcial · n/a sem spec dedicada.

| Arquivo do legado | Unit | Cobertura |
|-------------------|------|-----------|
| `core/views.py` (`capturar`) | captura | 🟢 |
| `core/views.py` (`relatorio_pdf`) | relatorio | 🟢 |
| `core/views.py` (`registrar_conta`) | contas-acesso | 🟢 |
| `core/models.py` (`Caso`) | casos | 🟢 |
| `core/models.py` (`Link`) | links | 🟢 |
| `core/models.py` (`Captura`) | captura / integridade-auditoria | 🟢 |
| `core/models.py` (`ConsultaProvedor`) | provedor-rdap | 🟢 |
| `core/models.py` (`Auditoria`, `RegistroEncadeado`) | integridade-auditoria | 🟢 |
| `core/provedor.py` | provedor-rdap | 🟢 |
| `core/utils.py` | captura / integridade-auditoria | 🟢 |
| `core/auditoria.py` | integridade-auditoria | 🟢 |
| `core/sinais.py` | integridade-auditoria | 🟢 |
| `core/forms.py` | contas-acesso | 🟢 |
| `core/admin.py` | links / casos / permissions.md | 🟢 |
| `core/context_processors.py` | contas-acesso | 🟡 |
| `config/urls.py` | (roteamento transversal) | 🟢 |
| `config/settings.py` | (config transversal) | 🟡 |
| `core/management/commands/criar_perfis.py` | contas-acesso | 🟢 |
| `core/management/commands/criar_dono.py` | contas-acesso | 🟢 |
| `core/management/commands/verificar_integridade.py` | integridade-auditoria | 🟢 |
| `core/management/commands/enriquecer_capturas.py` | provedor-rdap | 🟢 |
| `core/management/commands/consultar_ip.py` | provedor-rdap | 🟢 |
| `core/management/commands/criar_dados_teste.py` | (apoio a teste) | n/a |
| `core/management/commands/criar_link_teste.py` | (apoio a teste) | n/a |
| `templates/` | contas-acesso / relatorio | 🟡 |
| `core/tests.py` | (cobre todas as units) | 🟢 |

**Cobertura estimada:** ~92% dos arquivos de produção mapeados a uma unit (os n/a são utilitários de teste/demonstração).
