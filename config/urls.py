from django.conf import settings
from django.contrib import admin
from django.urls import path

from core import views

if settings.EXIGIR_2FA:
    from django_otp.admin import OTPAdminSite
    admin.site.__class__ = OTPAdminSite

admin.site.site_header = "Sistema de Captura de IP — Uso Policial Restrito"
admin.site.site_title = "Captura de IP"
admin.site.index_title = "Painel"

urlpatterns = [
    path(settings.ADMIN_PATH, admin.site.urls),
    path("r/<str:token>", views.capturar, name="capturar"),
    path("relatorio/link/<int:pk>.pdf", views.relatorio_pdf, name="relatorio_pdf"),
]
