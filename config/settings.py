"""
Configurações do sistema de captura de IP para uso policial.
Valores sensíveis vêm do arquivo .env (copie .env.exemplo para .env).
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR / ".env")
except ImportError:
    pass


def env_bool(nome, padrao=False):
    return os.environ.get(nome, str(padrao)).strip().lower() in ("1", "true", "sim", "yes")


def env_lista(nome, padrao=""):
    return [x.strip() for x in os.environ.get(nome, padrao).split(",") if x.strip()]


SECRET_KEY = os.environ.get("SECRET_KEY", "troque-esta-chave-em-producao")
DEBUG = env_bool("DEBUG", True)
ALLOWED_HOSTS = env_lista("ALLOWED_HOSTS", "127.0.0.1,localhost")

# ---------------------------------------------------------------------------
# Regras de negócio / governança
# ---------------------------------------------------------------------------
# Exigir decisão judicial vigente vinculada ao caso para ativar um link
EXIGIR_DECISAO_JUDICIAL = env_bool("EXIGIR_DECISAO_JUDICIAL", True)
# Exigir 2FA (TOTP) para entrar no painel
EXIGIR_2FA = env_bool("EXIGIR_2FA", False)
# Endereço público usado para montar os links de captura
URL_BASE_CAPTURA = os.environ.get("URL_BASE_CAPTURA", "http://127.0.0.1:8000").rstrip("/")
# Caminho do painel (evite /admin/ em produção)
ADMIN_PATH = os.environ.get("ADMIN_PATH", "painel/").strip("/") + "/"
# IPs dos proxies (Nginx) em que se confia para ler X-Real-IP / X-Real-Port
PROXIES_CONFIAVEIS = env_lista("PROXIES_CONFIAVEIS", "")
# Bases MaxMind GeoLite2 (offline). Baixe em maxmind.com (conta gratuita).
GEOIP_CITY_DB = os.environ.get("GEOIP_CITY_DB", str(BASE_DIR / "geoip" / "GeoLite2-City.mmdb"))
GEOIP_ASN_DB = os.environ.get("GEOIP_ASN_DB", str(BASE_DIR / "geoip" / "GeoLite2-ASN.mmdb"))
# Autocadastro: permite solicitar conta (nasce INATIVA, aguardando aprovação)
PERMITIR_AUTOCADASTRO = env_bool("PERMITIR_AUTOCADASTRO", True)
# Restringe o e-mail do autocadastro a domínios institucionais (vazio = qualquer)
DOMINIOS_EMAIL_PERMITIDOS = env_lista("DOMINIOS_EMAIL_PERMITIDOS", "")

# E-mail (necessário para recuperação de senha). Console = imprime no terminal.
EMAIL_BACKEND = os.environ.get(
    "EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend")
EMAIL_HOST = os.environ.get("EMAIL_HOST", "")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True)
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "nao-responder@captura.local")
SERVER_EMAIL = DEFAULT_FROM_EMAIL
# Destinatários das notificações de nova solicitação de conta (nome:email,...)
_admins = env_lista("ADMINS_EMAIL", "")
ADMINS = [("Administrador", e) for e in _admins]

# Consulta do titular do IP via RDAP (registro.br / registros regionais)
CONSULTA_RDAP_ATIVA = env_bool("CONSULTA_RDAP_ATIVA", True)
RDAP_NO_RELATORIO = env_bool("RDAP_NO_RELATORIO", True)  # consulta pendentes ao gerar PDF
RDAP_REGISTRO_BR = os.environ.get("RDAP_REGISTRO_BR", "https://rdap.registro.br/ip/")
RDAP_GENERICO = os.environ.get("RDAP_GENERICO", "https://rdap.org/ip/")
RDAP_TIMEOUT = int(os.environ.get("RDAP_TIMEOUT", "10"))
RDAP_CACHE_DIAS = int(os.environ.get("RDAP_CACHE_DIAS", "30"))

# ---------------------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

if EXIGIR_2FA:
    INSTALLED_APPS += ["django_otp", "django_otp.plugins.otp_totp"]
    MIDDLEWARE.insert(MIDDLEWARE.index(
        "django.contrib.auth.middleware.AuthenticationMiddleware") + 1,
        "django_otp.middleware.OTPMiddleware")

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.flags",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Banco: SQLite para desenvolvimento; PostgreSQL se DB_NAME estiver definido
if os.environ.get("DB_NAME"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ["DB_NAME"],
            "USER": os.environ.get("DB_USER", ""),
            "PASSWORD": os.environ.get("DB_PASSWORD", ""),
            "HOST": os.environ.get("DB_HOST", "localhost"),
            "PORT": os.environ.get("DB_PORT", "5432"),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
     "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True  # tudo é gravado em UTC no banco

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/arquivos/"
MEDIA_ROOT = BASE_DIR / "arquivos_protegidos"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_URL = "/" + ADMIN_PATH + "login/"

# Sessão curta e segura
SESSION_COOKIE_AGE = 60 * 60 * 2
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_COOKIE_HTTPONLY = True

if not DEBUG:
    SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", True)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    CSRF_TRUSTED_ORIGINS = env_lista("CSRF_TRUSTED_ORIGINS", "")
