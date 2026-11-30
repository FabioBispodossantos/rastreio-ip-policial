# C4 — Nível 3: Componentes (App Django)

> Gerado pelo Architect.

```mermaid
C4Component
    title App Django — Componentes

    Container_Boundary(b, "App Django") {
        Component(urls, "urls.py", "Router", "Mapa de rotas")
        Component(capt, "capturar()", "View", "Registra conexão e redireciona")
        Component(rel, "relatorio_pdf()", "View", "PDF probatório")
        Component(reg, "registrar_conta()", "View", "Autocadastro")
        Component(models, "models.py", "Domínio/ORM", "Caso, Link, Captura, Auditoria")
        Component(chain, "RegistroEncadeado", "Domínio", "Imutabilidade + hash")
        Component(prov, "provedor.py", "Serviço", "RDAP registro.br/RIR")
        Component(utils, "utils.py", "Util", "IP/porta, robô, GeoIP, hash")
        Component(admin, "admin.py", "Painel", "CRUD, aprovação, permissões")
        Component(aud, "auditoria.py", "Serviço", "Trilha imutável")
    }

    Rel(urls, capt, "/r/<token>")
    Rel(urls, rel, "/relatorio/...")
    Rel(urls, reg, "/painel/registrar/")
    Rel(capt, models, "cria Captura")
    Rel(capt, utils, "ip/porta/robô/geo")
    Rel(models, chain, "herda")
    Rel(chain, utils, "calcular_hash")
    Rel(rel, prov, "enriquece titular")
    Rel(admin, models, "gerencia")
    Rel(admin, aud, "registra ações")
```
