"""
Django settings for tallerdudu project (Taller El Dudu).

Configuración por entorno con django-environ: los valores propios de cada
despliegue viven en un archivo `.env` en la raíz del proyecto (ver `.env.example`
y `docs/DESPLIEGUE.md`). Sin `.env`, los valores por defecto sirven para
desarrollo local.
"""

from pathlib import Path

import environ
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, False),
)
environ.Env.read_env(BASE_DIR / ".env")

_INSECURE_KEY = "django-insecure-dev-only-change-me-before-deploy"
SECRET_KEY = env("DJANGO_SECRET_KEY", default=_INSECURE_KEY)

DEBUG = env.bool("DEBUG", default=False)

ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])

# En producción no se permite arrancar con la clave de desarrollo ni con hosts
# comodín: son errores que rompen la seguridad de forma silenciosa.
if not DEBUG:
    if SECRET_KEY == _INSECURE_KEY:
        raise ImproperlyConfigured(
            "Falta DJANGO_SECRET_KEY en .env (o DEBUG=True para desarrollo)."
        )
    if not ALLOWED_HOSTS or "*" in ALLOWED_HOSTS:
        raise ImproperlyConfigured(
            "Define ALLOWED_HOSTS con el/los dominios reales en .env."
        )

# CSRF necesita el esquema completo (Django 4+). Por defecto, https de cada host.
CSRF_TRUSTED_ORIGINS = env.list(
    "CSRF_TRUSTED_ORIGINS",
    default=[
        f"https://{h}"
        for h in ALLOWED_HOSTS
        if h not in ("localhost", "127.0.0.1", "[::1]")
    ],
)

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


# SQLite. La ruta se puede mover fuera de la carpeta pública con SQLITE_PATH.
# journal_mode=WAL y un timeout más alto reducen los errores "database is locked"
# cuando Passenger levanta varios procesos.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": env("SQLITE_PATH", default=str(BASE_DIR / "db.sqlite3")),
        "OPTIONS": {
            "timeout": 20,
            "init_command": (
                "PRAGMA journal_mode=WAL;"
                "PRAGMA synchronous=NORMAL;"
                "PRAGMA busy_timeout=20000;"
            ),
        },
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
# Solo las carpetas servibles. `static/src/` (fuente de Tailwind) queda fuera a
# propósito: collectstatic no debe procesar input.css ni su @import.
STATICFILES_DIRS = [
    ("css", BASE_DIR / "static" / "css"),
    ("js", BASE_DIR / "static" / "js"),
    ("img", BASE_DIR / "static" / "img"),
]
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
MEDIA_ROOT = env("MEDIA_ROOT", default=str(BASE_DIR / "media"))

# Whitenoise sirve /static/ pero no /media/. Por defecto Django sirve /media/
# (suficiente para las pocas fotos de ofertas de este sitio). Si el hosting lo
# sirve por Apache/nginx, poner SERVE_MEDIA=False en .env.
SERVE_MEDIA = env.bool("SERVE_MEDIA", default=True)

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

# Logs. En producción, además de la consola (que Passenger manda a los logs de
# cPanel), se escribe a un archivo rotativo en LOG_DIR.
LOG_DIR = Path(env("LOG_DIR", default=str(BASE_DIR / "logs")))
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {"format": "[{asctime}] {levelname} {name}: {message}", "style": "{"}
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "simple"},
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": str(LOG_DIR / "app.log"),
            "maxBytes": 2 * 1024 * 1024,
            "backupCount": 5,
            "encoding": "utf-8",
            "formatter": "simple",
        },
    },
    "root": {"handlers": ["console", "file"], "level": "WARNING"},
    "loggers": {
        # Avisos de citas / WhatsApp y demás logs propios.
        "core": {"handlers": ["console", "file"], "level": "INFO", "propagate": False},
        "django.request": {
            "handlers": ["console", "file"],
            "level": "WARNING",
            "propagate": False,
        },
    },
}

# --- Endurecimiento para producción (DEBUG=False) ---
if not DEBUG:
    # cPanel/Apache termina el TLS y reenvía la petición como http; este header
    # le dice a Django que la conexión original era segura.
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True

    # Redirige http -> https desde Django. Por defecto False: los hostings con
    # cPanel/AutoSSL suelen forzar https por su cuenta, y si el proxy no manda
    # X-Forwarded-Proto un redirect aquí causa un bucle infinito. Actívalo con
    # SECURE_SSL_REDIRECT=True solo si el hosting NO redirige y el proxy sí manda
    # la cabecera.
    SECURE_SSL_REDIRECT = env.bool("SECURE_SSL_REDIRECT", default=False)

    # HSTS: empieza en 0. Subir a 31536000 (1 año) SOLO cuando estés seguro de que
    # el sitio siempre irá por https (es difícil de revertir).
    SECURE_HSTS_SECONDS = env.int("SECURE_HSTS_SECONDS", default=0)
    SECURE_HSTS_INCLUDE_SUBDOMAINS = env.bool(
        "SECURE_HSTS_INCLUDE_SUBDOMAINS", default=False
    )
    SECURE_HSTS_PRELOAD = env.bool("SECURE_HSTS_PRELOAD", default=False)

    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = "DENY"
    SECURE_REFERRER_POLICY = "same-origin"
