import io
import json
from datetime import timedelta
from unittest import mock
from django.core import mail

from django.contrib.auth.models import Permission, User
from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils import timezone

from .models import Auditoria, Captura, Caso, ConsultaProvedor, Link
from .provedor import extrair


RDAP_EXEMPLO = {
    "objectClassName": "ip network", "handle": "200.152.32.0/19",
    "startAddress": "200.152.32.0", "endAddress": "200.152.63.255",
    "ipVersion": "v4", "name": "PROVEDOR-EXEMPLO", "country": "BR",
    "cidr0_cidrs": [{"v4prefix": "200.152.32.0", "length": 19}],
    "nicbr_autnum": 64500,
    "events": [{"eventAction": "registration", "eventDate": "2001-05-10T12:00:00Z"},
               {"eventAction": "last changed", "eventDate": "2024-01-02T10:00:00Z"}],
    "entities": [{
        "objectClassName": "entity", "handle": "12345678000199", "roles": ["registrant"],
        "publicIds": [{"type": "cnpj", "identifier": "12.345.678/0001-99"}],
        "legalRepresentative": "Fulano de Tal",
        "vcardArray": ["vcard", [["version", {}, "text", "4.0"],
                                 ["fn", {}, "text", "Provedor Exemplo de Internet Ltda"],
                                 ["adr", {"lang": "pt"}, "text",
                                  ["", "", ["Rua X, 100"], "Brasília", "DF", "70000-000", "BR"]]]],
        "entities": [{
            "objectClassName": "entity", "handle": "ABU123", "roles": ["abuse"],
            "vcardArray": ["vcard", [["fn", {}, "text", "Abuse Team"],
                                     ["email", {}, "text", "abuse@exemplo.com.br"]]]}]
    }]
}


def falso_baixar(url, timeout):
    return url, json.dumps(RDAP_EXEMPLO).encode()


class BaseTeste(TestCase):
    def setUp(self):
        p = mock.patch("core.provedor._baixar", side_effect=falso_baixar)
        self.mock_rede = p.start()
        self.addCleanup(p.stop)
        self.agente = User.objects.create_user("agente", password="x", is_staff=True)
        self.chefe = User.objects.create_user("chefe", password="x", is_staff=True)
        for cod in ("aprovar_link", "gerar_relatorio", "ver_todos_casos",
                    "view_link", "change_link"):
            self.chefe.user_permissions.add(Permission.objects.get(codename=cod))
        self.caso = Caso.objects.create(
            numero_procedimento="RIF-001/2026", unidade="NI", responsavel=self.agente,
            decisao_numero="0700001-00.2026.8.07.0001", decisao_vara="1ª Vara Criminal",
            decisao_validade=timezone.localdate() + timedelta(days=30))
        self.link = Link.objects.create(
            caso=self.caso, destino="https://www.google.com", finalidade="teste",
            validade=timezone.now() + timedelta(days=1), criado_por=self.agente)

    def ativar(self):
        self.link.status = Link.Status.ATIVO
        self.link.aprovado_por = self.chefe
        self.link.save()


class CapturaTeste(BaseTeste):
    def test_pendente_nao_captura(self):
        r = self.client.get(f"/r/{self.link.token}")
        self.assertEqual(r.status_code, 404)
        self.assertEqual(Captura.objects.count(), 0)

    def test_ativo_captura_e_redireciona(self):
        self.ativar()
        r = self.client.get(f"/r/{self.link.token}", HTTP_USER_AGENT="Mozilla/5.0 (Windows NT 10.0)",
                            REMOTE_ADDR="200.152.38.5", REMOTE_PORT="51234")
        self.assertEqual(r.status_code, 302)
        self.assertEqual(r["Location"], "https://www.google.com")
        c = Captura.objects.get()
        self.assertEqual((c.ip, c.porta_origem, c.provavel_robo), ("200.152.38.5", 51234, False))
        self.assertTrue(c.integro())

    def test_robo_whatsapp_marcado(self):
        self.ativar()
        self.client.get(f"/r/{self.link.token}", HTTP_USER_AGENT="WhatsApp/2.23.20.0")
        self.assertTrue(Captura.objects.get().provavel_robo)

    def test_decisao_vencida_bloqueia(self):
        self.ativar()
        self.caso.decisao_validade = timezone.localdate() - timedelta(days=1)
        self.caso.save()
        self.assertEqual(self.client.get(f"/r/{self.link.token}").status_code, 404)

    @override_settings(PROXIES_CONFIAVEIS=["127.0.0.1"])
    def test_proxy_confiavel(self):
        self.ativar()
        self.client.get(f"/r/{self.link.token}", REMOTE_ADDR="127.0.0.1",
                        HTTP_X_REAL_IP="177.10.20.30", HTTP_X_REAL_PORT="40000",
                        HTTP_USER_AGENT="Mozilla/5.0")
        c = Captura.objects.get()
        self.assertEqual((c.ip, c.porta_origem), ("177.10.20.30", 40000))

    def test_cabecalho_falso_ignorado_sem_proxy(self):
        self.ativar()
        self.client.get(f"/r/{self.link.token}", REMOTE_ADDR="200.1.1.1",
                        HTTP_X_REAL_IP="8.8.8.8", HTTP_USER_AGENT="Mozilla/5.0")
        self.assertEqual(Captura.objects.get().ip, "200.1.1.1")


class ImutabilidadeTeste(BaseTeste):
    def test_nao_altera_nem_apaga(self):
        self.ativar()
        self.client.get(f"/r/{self.link.token}", HTTP_USER_AGENT="Mozilla/5.0")
        c = Captura.objects.get()
        with self.assertRaises(PermissionDenied):
            c.save()
        with self.assertRaises(PermissionDenied):
            c.delete()

    def test_adulteracao_detectada(self):
        self.ativar()
        for _ in range(3):
            self.client.get(f"/r/{self.link.token}", HTTP_USER_AGENT="Mozilla/5.0")
        Captura.objects.filter(id=Captura.objects.order_by("id")[1].id).update(ip="1.2.3.4")
        with self.assertRaises(SystemExit):
            call_command("verificar_integridade", stdout=io.StringIO())


class AprovacaoTeste(BaseTeste):
    def _aprovar_como(self, user):
        self.client.force_login(user)
        return self.client.post("/painel/core/link/", {
            "action": "aprovar", "_selected_action": [self.link.pk]}, follow=True)

    def test_criador_nao_aprova_proprio(self):
        self.agente.user_permissions.add(Permission.objects.get(codename="aprovar_link"))
        self._aprovar_como(self.agente)
        self.link.refresh_from_db()
        self.assertEqual(self.link.status, Link.Status.PENDENTE)

    def test_chefe_aprova_e_audita(self):
        self._aprovar_como(self.chefe)
        self.link.refresh_from_db()
        self.assertEqual(self.link.status, Link.Status.ATIVO)
        self.assertTrue(Auditoria.objects.filter(acao="aprovou_link").exists())

    def test_relatorio_pdf(self):
        self._aprovar_como(self.chefe)
        self.client.get(f"/r/{self.link.token}", HTTP_USER_AGENT="Mozilla/5.0",
                        REMOTE_ADDR="200.152.38.5", REMOTE_PORT="51234")
        self.assertEqual(Captura.objects.count(), 1)
        r = self.client.get(f"/relatorio/link/{self.link.pk}.pdf")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.content.startswith(b"%PDF"))
        self.assertTrue(Auditoria.objects.filter(acao="gerou_relatorio").exists())

    def test_agente_sem_permissao_nao_gera_relatorio(self):
        self.client.force_login(self.agente)
        r = self.client.get(f"/relatorio/link/{self.link.pk}.pdf")
        self.assertEqual(r.status_code, 403)


class RdapTeste(BaseTeste):
    def test_extrair_formato_registro_br(self):
        r = extrair(RDAP_EXEMPLO)
        self.assertEqual(r["titular_nome"], "Provedor Exemplo de Internet Ltda")
        self.assertEqual(r["titular_documento"], "12.345.678/0001-99")
        self.assertEqual(r["bloco"], "200.152.32.0/19")
        self.assertEqual(r["asn"], "64500")
        self.assertEqual(r["email_abuso"], "abuse@exemplo.com.br")
        self.assertEqual(r["representante_legal"], "Fulano de Tal")
        self.assertIn("Brasília", r["endereco"])

    def _capturar(self):
        self.ativar()
        self.client.get(f"/r/{self.link.token}", HTTP_USER_AGENT="Mozilla/5.0",
                        REMOTE_ADDR="200.152.38.5", REMOTE_PORT="51234")
        return Captura.objects.latest("id")

    def test_relatorio_consulta_e_cacheia(self):
        cap = self._capturar()
        self.client.force_login(self.chefe)
        r = self.client.get(f"/relatorio/link/{self.link.pk}.pdf")
        self.assertEqual(r.status_code, 200)
        cp = ConsultaProvedor.objects.get(captura=cap)
        self.assertTrue(cp.sucesso and cp.integro())
        self.assertIn("rdap.registro.br", cp.fonte_url)
        # segundo relatório não consulta de novo
        self.client.get(f"/relatorio/link/{self.link.pk}.pdf")
        self.assertEqual(self.mock_rede.call_count, 1)
        # outra captura do mesmo IP reaproveita (sem rede)
        self.client.get(f"/r/{self.link.token}", HTTP_USER_AGENT="Mozilla/5.0",
                        REMOTE_ADDR="200.152.38.5")
        self.client.get(f"/relatorio/link/{self.link.pk}.pdf")
        self.assertEqual(self.mock_rede.call_count, 1)
        self.assertEqual(ConsultaProvedor.objects.count(), 2)

    def test_fallback_para_rdap_org(self):
        import urllib.error
        def baixar(url, timeout):
            if "registro.br" in url:
                raise urllib.error.HTTPError(url, 404, "nf", None, None)
            return "https://rdap.lacnic.net/rdap/ip/x", json.dumps(RDAP_EXEMPLO).encode()
        self.mock_rede.side_effect = baixar
        cap = self._capturar()
        from .provedor import enriquecer
        c = enriquecer(cap)
        self.assertTrue(c.sucesso)
        self.assertIn("lacnic", c.fonte_url)

    def test_falha_registrada(self):
        self.mock_rede.side_effect = TimeoutError("tempo esgotado")
        cap = self._capturar()
        from .provedor import enriquecer
        c = enriquecer(cap)
        self.assertFalse(c.sucesso)
        self.assertIn("tempo esgotado", c.erro)

    def test_acao_admin(self):
        cap = self._capturar()
        self.chefe.user_permissions.add(Permission.objects.get(codename="view_captura"))
        self.client.force_login(self.chefe)
        self.client.post("/painel/core/captura/", {"action": "consultar_provedor",
                                                   "_selected_action": [cap.pk]}, follow=True)
        self.assertTrue(ConsultaProvedor.objects.filter(captura=cap, sucesso=True).exists())

    def test_integridade_inclui_consultas(self):
        cap = self._capturar()
        from .provedor import enriquecer
        c = enriquecer(cap)
        call_command("verificar_integridade", stdout=io.StringIO())
        ConsultaProvedor.objects.filter(pk=c.pk).update(titular_nome="Outro")
        with self.assertRaises(SystemExit):
            call_command("verificar_integridade", stdout=io.StringIO())

    def test_comando_consultar_ip(self):
        out = io.StringIO()
        call_command("consultar_ip", "200.152.38.5", stdout=out)
        self.assertIn("Provedor Exemplo de Internet Ltda", out.getvalue())
        self.assertIn("12.345.678/0001-99", out.getvalue())

    def test_ip_privado_nao_consulta(self):
        self.ativar()
        self.client.get(f"/r/{self.link.token}", HTTP_USER_AGENT="Mozilla/5.0")  # 127.0.0.1
        from .provedor import enriquecer
        c = enriquecer(Captura.objects.get())
        self.assertFalse(c.sucesso)
        self.assertEqual(self.mock_rede.call_count, 0)


class ContaESenhaTeste(BaseTeste):
    def test_login_mostra_links(self):
        html = self.client.get("/painel/login/").content.decode()
        self.assertIn("/painel/senha/", html)
        self.assertIn("Esqueceu", html)
        self.assertIn("/painel/registrar/", html)
        self.assertIn("Solicitar acesso", html)

    def test_cadastro_cria_conta_inativa(self):
        r = self.client.post("/painel/registrar/", {
            "username": "novato", "first_name": "Joao Teste",
            "email": "joao@pcdf.gov.br", "matricula": "12345",
            "password1": "SenhaForte2026!", "password2": "SenhaForte2026!"})
        self.assertEqual(r.status_code, 200)
        u = User.objects.get(username="novato")
        self.assertFalse(u.is_active)       # nasce inativo
        self.assertFalse(u.is_staff)        # e sem acesso ao painel
        self.assertEqual(u.groups.count(), 0)
        self.assertTrue(Auditoria.objects.filter(acao="solicitou_conta").exists())

    def test_inativo_nao_loga(self):
        User.objects.create_user("novato", password="SenhaForte2026!", is_active=False)
        self.assertFalse(self.client.login(username="novato", password="SenhaForte2026!"))

    def test_email_duplicado_rejeitado(self):
        User.objects.create_user("ja", email="dup@pcdf.gov.br", password="x")
        r = self.client.post("/painel/registrar/", {
            "username": "outro", "first_name": "X", "email": "dup@pcdf.gov.br",
            "matricula": "1", "password1": "SenhaForte2026!", "password2": "SenhaForte2026!"})
        self.assertFalse(User.objects.filter(username="outro").exists())
        self.assertContains(r, "Já existe uma conta")

    @override_settings(DOMINIOS_EMAIL_PERMITIDOS=["pcdf.gov.br"])
    def test_dominio_restrito(self):
        r = self.client.post("/painel/registrar/", {
            "username": "forasteiro", "first_name": "X", "email": "x@gmail.com",
            "matricula": "1", "password1": "SenhaForte2026!", "password2": "SenhaForte2026!"})
        self.assertFalse(User.objects.filter(username="forasteiro").exists())
        self.assertContains(r, "institucional")

    @override_settings(PERMITIR_AUTOCADASTRO=False)
    def test_autocadastro_desligado(self):
        self.assertEqual(self.client.get("/painel/registrar/").status_code, 404)

    def test_recuperar_senha_envia_email(self):
        User.objects.create_user("ativo", email="ativo@pcdf.gov.br", password="x")
        r = self.client.post("/painel/senha/", {"email": "ativo@pcdf.gov.br"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("senha/confirmar/", mail.outbox[0].body)

    def test_inativo_nao_recebe_reset(self):
        User.objects.create_user("inativo2", email="in@pcdf.gov.br", password="x",
                                 is_active=False)
        self.client.post("/painel/senha/", {"email": "in@pcdf.gov.br"})
        self.assertEqual(len(mail.outbox), 0)


class IpEncaminhadoTeste(BaseTeste):
    """Captura do IP real atrás de túnel/proxy confiável (Cloudflare, X-Forwarded-For)."""

    @override_settings(PROXIES_CONFIAVEIS=["127.0.0.1"])
    def test_cf_connecting_ip(self):
        self.ativar()
        self.client.get(f"/r/{self.link.token}", REMOTE_ADDR="127.0.0.1",
                        HTTP_CF_CONNECTING_IP="177.20.30.40", HTTP_USER_AGENT="Mozilla/5.0")
        self.assertEqual(Captura.objects.get().ip, "177.20.30.40")

    @override_settings(PROXIES_CONFIAVEIS=["127.0.0.1"])
    def test_x_forwarded_for_primeiro_hop(self):
        self.ativar()
        self.client.get(f"/r/{self.link.token}", REMOTE_ADDR="127.0.0.1",
                        HTTP_X_FORWARDED_FOR="200.150.10.5, 10.0.0.1",
                        HTTP_USER_AGENT="Mozilla/5.0")
        self.assertEqual(Captura.objects.get().ip, "200.150.10.5")

    @override_settings(PROXIES_CONFIAVEIS=["127.0.0.1"])
    def test_x_real_ip_tem_precedencia(self):
        self.ativar()
        self.client.get(f"/r/{self.link.token}", REMOTE_ADDR="127.0.0.1",
                        HTTP_X_REAL_IP="1.1.1.1", HTTP_CF_CONNECTING_IP="2.2.2.2",
                        HTTP_USER_AGENT="Mozilla/5.0")
        self.assertEqual(Captura.objects.get().ip, "1.1.1.1")

    def test_encaminhado_ignorado_sem_proxy(self):
        self.ativar()
        self.client.get(f"/r/{self.link.token}", REMOTE_ADDR="200.1.1.1",
                        HTTP_CF_CONNECTING_IP="8.8.8.8", HTTP_USER_AGENT="Mozilla/5.0")
        self.assertEqual(Captura.objects.get().ip, "200.1.1.1")
