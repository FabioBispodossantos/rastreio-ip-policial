from django.conf import settings
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path

from core import views

if settings.EXIGIR_2FA:
    from django_otp.admin import OTPAdminSite
    admin.site.__class__ = OTPAdminSite

admin.site.site_header = "Sistema de Captura de IP — Uso Policial Restrito"
admin.site.site_title = "Captura de IP"
admin.site.index_title = "Painel"

P = settings.ADMIN_PATH  # ex.: "painel/"

urlpatterns = [
    # Recuperação de senha (fluxo padrão do Django, por e-mail com token).
    # A URL com nome 'admin_password_reset' faz o link aparecer na tela de login.
    path(P + "senha/", auth_views.PasswordResetView.as_view(
        email_template_name="registration/password_reset_email.html",
        subject_template_name="registration/password_reset_subject.txt"),
        name="admin_password_reset"),
    path(P + "senha/enviado/", auth_views.PasswordResetDoneView.as_view(),
         name="password_reset_done"),
    path(P + "senha/confirmar/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(),
         name="password_reset_confirm"),
    path(P + "senha/concluido/", auth_views.PasswordResetCompleteView.as_view(),
         name="password_reset_complete"),

    # Autocadastro (conta nasce inativa, aguardando aprovação)
    path(P + "registrar/", views.registrar_conta, name="registrar"),

    path(settings.ADMIN_PATH, admin.site.urls),
    path("r/<str:token>", views.capturar, name="capturar"),
    path("relatorio/link/<int:pk>.pdf", views.relatorio_pdf, name="relatorio_pdf"),
]
