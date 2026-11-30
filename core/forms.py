from django import forms
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegistroForm(UserCreationForm):
    """
    Solicitação de conta. A conta criada nasce INATIVA e sem perfil:
    um administrador precisa ativá-la e atribuir um grupo (Agente/Chefe/Auditor).
    """
    first_name = forms.CharField(label="Nome completo", max_length=150, required=True)
    email = forms.EmailField(label="E-mail institucional", required=True)
    matricula = forms.CharField(label="Matrícula funcional", max_length=30, required=True,
                                help_text="Usada pelo administrador para conferir sua identidade.")

    class Meta:
        model = User
        fields = ("username", "first_name", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Já existe uma conta com este e-mail.")
        permitidos = [d.lower().lstrip("@") for d in settings.DOMINIOS_EMAIL_PERMITIDOS]
        if permitidos and email.split("@")[-1] not in permitidos:
            raise forms.ValidationError(
                "Use um e-mail institucional (@" + ", @".join(permitidos) + ").")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.is_active = False   # aguardando aprovação
        user.is_staff = False
        if commit:
            user.save()
        return user
