# C4 — Nível 2: Contêineres

> Gerado pelo Architect.

```mermaid
C4Container
    title Sistema de Captura de IP — Contêineres

    Person(user, "Agente / Chefe / Auditor")
    Person(alvo, "Alvo")

    Container_Boundary(b, "Sistema de Captura de IP") {
        Container(nginx, "Nginx", "Reverse proxy", "HTTPS, repassa X-Real-IP/Port, restringe painel")
        Container(web, "App Django (Gunicorn)", "Python/Django", "views, admin, RDAP, hash")
        ContainerDb(db, "Banco", "PostgreSQL/SQLite", "Casos, Links, Capturas, Auditoria")
        Container(geo, "GeoLite2", "Arquivos .mmdb", "Geolocalização local")
    }

    System_Ext(rdap, "registro.br / RDAP")
    System_Ext(smtp, "SMTP")

    Rel(user, nginx, "HTTPS (painel/relatório)")
    Rel(alvo, nginx, "HTTP/HTTPS /r/<token>")
    Rel(nginx, web, "proxy_pass")
    Rel(web, db, "ORM")
    Rel(web, geo, "lê .mmdb")
    Rel(web, rdap, "HTTPS (opcional)")
    Rel(web, smtp, "SMTP")
```
