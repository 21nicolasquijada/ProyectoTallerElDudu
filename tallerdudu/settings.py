"""
Django settings for tallerdudu project (Taller El Dudu).
"""

from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, False),
)
environ.Env.read_env(BASE_DIR / ".env")

SECRET_KEY = env(
    "DJANGO_SECRET_KEY",
    default="django-insecure-dev-only-change-me-before-deploy",
)

DEBUG = env.bool("DEBUG", default=True)

ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])

# Site metadata used across templates (SEO, WhatsApp button, JSON-LD)
SITE_NAME = "Taller El Dudu"
SITE_DOMAIN = env("SITE_DOMAIN", default="localhost:8000")
SITE_SCHEME = env("SITE_SCHEME", default="http" if DEBUG else "https")
BUSINESS = {
    "nombre": "Taller El Dudu",
    "descripcion": (
        "Taller especializado en neumáticos y llantas en Viña del Mar. "
        "Venta, asesoría y montaje."
    ),
    "telefono_whatsapp": "56977052009",
    "whatsapp_mensaje": "Hola Taller El Dudu, quiero consultar por neumáticos/llantas.",
    "direccion": "Arturo Godoy 115, Paradero 5½",
    "ciudad": "Viña del Mar",
    "region": "Valparaíso",
    "region_codigo": "CL-VS",
    "pais": "Chile",
    "pais_codigo": "CL",
    # Coordenadas APROXIMADAS de Arturo Godoy 115 (Paradero 5½), Viña del Mar.
    # Ajustar con el pin real de Google Maps (clic derecho → copiar coordenadas).
    # Como texto para que las plantillas no las localicen (coma decimal).
    "lat": "-33.01950",
    "lng": "-71.53610",
    # Zonas que atiende el taller (SEO local).
    "zonas": ["Viña del Mar", "Valparaíso", "Quilpué", "Villa Alemana", "Concón"],
}

# Perfiles de redes sociales del negocio
SOCIAL = {
    "facebook_url": "https://www.facebook.com/p/Vulcanizacion-el-dudu-100067036423116/",
    "instagram_url": "https://www.instagram.com/vulcanizacioneldudu/",
    "instagram_handle": "vulcanizacioneldudu",
}

# Aviso por WhatsApp al taller cuando entra una cita nueva (ver core/notifications.py).
# Proveedor: CallMeBot (gratis). El WhatsApp del taller debe activarlo una vez y
# poner la API key que devuelve en WHATSAPP_NOTIFY_CALLMEBOT_APIKEY (.env).
WHATSAPP_NOTIFY = {
    "enabled": env.bool("WHATSAPP_NOTIFY_ENABLED", default=False),
    "provider": env("WHATSAPP_NOTIFY_PROVIDER", default="callmebot"),
    # Número que recibe el aviso. Por defecto, el WhatsApp del negocio.
    "callmebot_phone": env(
        "WHATSAPP_NOTIFY_CALLMEBOT_PHONE", default=BUSINESS["telefono_whatsapp"]
    ),
    "callmebot_apikey": env("WHATSAPP_NOTIFY_CALLMEBOT_APIKEY", default=""),
}

# Application definition

INSTALLED_APPS = [
    # No django.contrib.admin on purpose: the client uses a custom /panel/
    # dashboard instead of the built-in admin site.
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "django_cleanup.apps.CleanupConfig",
    "core",
    "dashboard",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "tallerdudu.urls"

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
                "core.context_processors.site_context",
            ],
        },
    },
]

WSGI_APPLICATION = "tallerdudu.wsgi.application"


DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}


AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# Internationalization

LANGUAGE_CODE = "es-cl"
TIME_ZONE = "America/Santiago"
USE_I18N = True
USE_TZ = True


# Static & media files

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

# Mobile uploads from phone cameras can be large; allow up to 16MB (the server
# re-encodes offer photos to WebP on save). OfertaForm rejects anything bigger
# with a friendly Spanish error.
DATA_UPLOAD_MAX_MEMORY_SIZE = 16 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 16 * 1024 * 1024

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Auth / custom dashboard (no django.contrib.admin in this project)
LOGIN_URL = "dashboard:login"
LOGIN_REDIRECT_URL = "dashboard:oferta_list"
LOGOUT_REDIRECT_URL = "dashboard:login"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"simple": {"format": "[{asctime}] {levelname} {name}: {message}", "style": "{"}},
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "simple"},
    },
    "root": {"handlers": ["console"], "level": "WARNING"},
    "loggers": {
        # Avisos de citas / WhatsApp y demás logs propios.
        "core": {"handlers": ["console"], "level": "INFO", "propagate": False},
    },
}

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
