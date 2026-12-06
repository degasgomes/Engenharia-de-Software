import os
from datetime import timedelta
from pathlib import Path
from urllib.parse import unquote, urlparse

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

# Em desenvolvimento (docker compose, testes) o DEBUG está ligado e há uma chave local.
# A imagem de produção (Dockerfile, alvo "producao") põe DJANGO_DEBUG=0: aí a chave é obrigatória.
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured(
            "Em produção (DJANGO_DEBUG=0) é obrigatório definir DJANGO_SECRET_KEY."
        )
    SECRET_KEY = "dev-apenas-nao-usar-em-producao-chave-local"
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,backend").split(",")
# O Render indica o domínio público do serviço nesta variável (render.yaml).
if os.environ.get("RENDER_EXTERNAL_HOSTNAME"):
    ALLOWED_HOSTS.append(os.environ["RENDER_EXTERNAL_HOSTNAME"])
# Endereço público do front-end (https://...), para o admin do Django aceitar os formulários.
CSRF_TRUSTED_ORIGINS = [
    o for o in os.environ.get("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",") if o
]

# Em produção o alojamento termina o HTTPS e reencaminha para o contentor.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https") if not DEBUG else None
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "drf_spectacular",
    # Módulos do back-end (EDS-10, secção 3.2)
    "contas",
    "pedidos",
    "priorizacao",
    # Sprint 4
    "requisitos",
    "backlog",
    "roadmap",
    "colaboracao",
    "integracao_ia",
    # Sprint 5
    "integracao_github",
    "metricas",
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
if not DEBUG:
    # Em produção serve os ficheiros estáticos (admin, documentação da API) sem nginx à frente.
    MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# PostgreSQL quando as variáveis existem (docker compose, CI, alojamento); SQLite para testes
# rápidos locais. O alojamento costuma dar um só endereço: DATABASE_URL=postgresql://u:p@host/bd.
if os.environ.get("DATABASE_URL"):
    _bd = urlparse(os.environ["DATABASE_URL"])
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": _bd.path.lstrip("/"),
            "USER": unquote(_bd.username or ""),
            "PASSWORD": unquote(_bd.password or ""),
            "HOST": _bd.hostname,
            "PORT": str(_bd.port or 5432),
        }
    }
elif os.environ.get("POSTGRES_DB"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ["POSTGRES_DB"],
            "USER": os.environ.get("POSTGRES_USER", "postgres"),
            "PASSWORD": os.environ.get("POSTGRES_PASSWORD", ""),
            "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_USER_MODEL = "contas.Utilizador"

# RNF-03: palavras-passe com Argon2
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
]

LANGUAGE_CODE = "pt-pt"
TIME_ZONE = "Europe/Lisbon"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# M-07: python manage.py loaddata dados_exemplo
FIXTURE_DIRS = [BASE_DIR / "fixtures"]

# SERIAL no modelo ER (EDS-14)
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

# ADR-005 e ADR-006
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=30),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Feature Request & Product Roadmap API",
    "VERSION": "1.0.0",
}

# E-mail de confirmação da submissão (EDS-12). Em desenvolvimento aparece na consola do backend.
EMAIL_BACKEND = os.environ.get(
    "DJANGO_EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend"
)
DEFAULT_FROM_EMAIL = os.environ.get(
    "DJANGO_DEFAULT_FROM_EMAIL", "FeatureFlow <nao-responder@featureflow.local>"
)

# ADR-004: o e-mail e as outras tarefas lentas saem do pedido HTTP e vão para o Worker (Celery),
# com o Redis como fila. Sem REDIS_URL (testes, execução local sem Docker) as tarefas correm
# logo, no mesmo processo.
REDIS_URL = os.environ.get("REDIS_URL", "")
CELERY_BROKER_URL = REDIS_URL or "memory://"
CELERY_TASK_ALWAYS_EAGER = not REDIS_URL
CELERY_TASK_EAGER_PROPAGATES = True
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
CELERY_TASK_IGNORE_RESULT = True
# US 4.3: o Worker procura stories atrasadas de hora a hora (o Dashboard também o faz ao abrir).
CELERY_BEAT_SCHEDULE = {
    "verificar-atrasos": {"task": "metricas.tasks.verificar_atrasos", "schedule": 3600},
}

# ADR-009: fornecedor de LLM. A chave fica no .env, fora do Git. Sem chave usa-se o adaptador
# falso, que devolve um esboço fixo e não faz chamadas à rede (testes, CI e demonstrações).
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
IA_ADAPTADOR = os.environ.get("IA_ADAPTADOR") or ("anthropic" if ANTHROPIC_API_KEY else "falso")
IA_MODELO = os.environ.get("IA_MODELO", "claude-opus-5-5")
IA_TIMEOUT_SEGUNDOS = float(os.environ.get("IA_TIMEOUT_SEGUNDOS", "20"))
IA_TENTATIVAS = 2

# Sprint 5: o GitHub assina os eventos do webhook com este segredo. Vazio: o webhook fica desligado.
GITHUB_WEBHOOK_SECRET = os.environ.get("GITHUB_WEBHOOK_SECRET", "")
