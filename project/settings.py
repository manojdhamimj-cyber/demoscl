import os
from datetime import timedelta
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv

# ----------------------
# Base Directory & Env
# ----------------------
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from .env file
load_dotenv(BASE_DIR / ".env")

# Determine environment: 'development' or 'production'
ENVIRONMENT = os.environ.get("ENVIRONMENT", "development")
IS_PRODUCTION = ENVIRONMENT == "production"

# VAPID Keys for Push Notifications
VAPID_PUBLIC_KEY = os.environ.get("VAPID_PUBLIC_KEY", "")
VAPID_PRIVATE_KEY = os.environ.get("VAPID_PRIVATE_KEY", "")
VAPID_ADMIN_EMAIL = os.environ.get("VAPID_ADMIN_EMAIL", "admin@avnschool.edu.np")

# ----------------------
# Security
# ----------------------
# Internationalization
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kathmandu"
USE_I18N = True
USE_TZ = True

SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY", "django-insecure-fallback-key-change-this-in-prod"
)
DEBUG = os.environ.get("DJANGO_DEBUG", str(not IS_PRODUCTION)).lower() == "true"
if DEBUG:
    ALLOWED_HOSTS = ["*"]
else:
    ALLOWED_HOSTS = os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")

# Trust origins for CSRF protection
CSRF_TRUSTED_ORIGINS = os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",")
if not CSRF_TRUSTED_ORIGINS or CSRF_TRUSTED_ORIGINS == [""]:
    CSRF_TRUSTED_ORIGINS = [
        "https://*.ngrok-free.dev",
        "https://*.ngrok.io",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]

# Production Security Headers
if IS_PRODUCTION:
    SECURE_SSL_REDIRECT = os.environ.get("SECURE_SSL_REDIRECT", "False") == "True"
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000  # 1 year
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    X_FRAME_OPTIONS = 'SAMEORIGIN'

# ----------------------
# Installed Apps
# ----------------------
INSTALLED_APPS = [
    "unfold",  # Modern admin theme - must be before django.contrib.admin
    "unfold.contrib.filters",  # Enhanced filters
    "unfold.contrib.forms",  # Better form widgets
    "unfold.contrib.import_export",  # Import/export support
    "import_export",                 # Core import-export logic and templates
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "django.contrib.sites",
    "rest_framework",
    "django_filters",
    "corsheaders",
    "drf_spectacular",
    "crispy_forms",
    "crispy_bootstrap5",
    "ckeditor",
    "taggit",
    "meta",
    "cms",
]

# ----------------------
# Middleware
# ----------------------
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",  # Enable WhiteNoise
    "cms.middleware.MediaCacheMiddleware",  # Enable browser caching for images & media assets
    "django.middleware.gzip.GZipMiddleware",  # Compress responses
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "project.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "cms/templates", BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.media",
                "cms.context_processors.site_config",
            ],
        },
    },
]

WSGI_APPLICATION = "project.wsgi.application"

# ----------------------
# Database Configuration
# ----------------------
# In development, we use SQLite by default. 
# In production, we use the DATABASE_URL (for PostgreSQL on GCE).
DATABASE_URL = os.environ.get("DATABASE_URL")
DB_NAME = os.environ.get("DB_NAME")

if IS_PRODUCTION and (DATABASE_URL or DB_NAME):
    if DATABASE_URL:
        DATABASES = {
            "default": dj_database_url.parse(
                DATABASE_URL,
                conn_max_age=600,
                ssl_require=os.environ.get("DB_SSL_REQUIRE", "True").lower() == "true",
            )
        }
    else:
        DATABASES = {
            "default": {
                "ENGINE": "django.db.backends.postgresql",
                "NAME": DB_NAME,
                "USER": os.environ.get("DB_USER", "postgres"),
                "PASSWORD": os.environ.get("DB_PASSWORD", ""),
                "HOST": os.environ.get("DB_HOST", "localhost"),
                "PORT": os.environ.get("DB_PORT", "5432"),
                "CONN_MAX_AGE": 600,
            }
        }
else:
    # Local SQLite for development or if no DATABASE_URL/DB_NAME is provided
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

# ----------------------
# Password Validation
# ----------------------
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
    },
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ----------------------
# Static + Media
# ----------------------
STATIC_URL = os.environ.get("STATIC_URL", "/static/")
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]

# WhiteNoise Configuration
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"
WHITENOISE_USE_FINDERS = True
WHITENOISE_AUTOREFRESH = DEBUG
WHITENOISE_MAX_AGE = 31536000  # 1 year cache for static assets

MEDIA_URL = os.environ.get("MEDIA_URL", "/media/")
MEDIA_ROOT = BASE_DIR / "media"
TEMPLATES[0]['OPTIONS']['builtins'] = []

# ----------------------
# Security Settings (Production Only)
# ----------------------
if IS_PRODUCTION:
    CSRF_COOKIE_SECURE = True
    SESSION_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = os.environ.get("SECURE_SSL_REDIRECT", "False") == "True"
    SECURE_HSTS_SECONDS = 31536000  # 1 year
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    # SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
else:
    CSRF_COOKIE_SECURE = False
    SESSION_COOKIE_SECURE = False
    SECURE_SSL_REDIRECT = False
    SECURE_HSTS_SECONDS = 0
    SECURE_HSTS_INCLUDE_SUBDOMAINS = False
    SECURE_HSTS_PRELOAD = False

SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

# ----------------------
# Default Auto Field
# ----------------------
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ----------------------
# Django Admin & Authentication Redirects
# ----------------------
X_FRAME_OPTIONS = "SAMEORIGIN"
LOGIN_REDIRECT_URL = "/admin/"
LOGIN_URL = "/admin/login/"
LOGOUT_REDIRECT_URL = "/admin/login/"


# ----------------------
# CORS Configuration
# ----------------------
CORS_ALLOWED_ORIGINS = os.environ.get(
    "CORS_ALLOWED_ORIGINS", "http://localhost:3000"
).split(",")

CORS_ALLOW_CREDENTIALS = True

# ----------------------
# REST Framework Configuration
# ----------------------
REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ],
}

# ----------------------
# Spectacular Configuration (API Documentation)
# ----------------------
SPECTACULAR_SETTINGS = {
    "TITLE": "School CMS API",
    "DESCRIPTION": "Modern School CMS API Documentation",
    "VERSION": "1.0.0",
    "SERVE_PERMISSIONS": ["rest_framework.permissions.AllowAny"],
}

# ----------------------
# CKEditor Configuration
# ----------------------
CKEDITOR_CONFIGS = {
    "default": {
        "toolbar": "full",
        "height": 400,
        "width": "100%",
    },
}

# ----------------------
# Crispy Forms
# ----------------------
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"

# ----------------------
# Cache Configuration
# ----------------------
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "unique-snowflake",
    }
}

# For production, use Redis:
# CACHES = {
#     "default": {
#         "BACKEND": "django_redis.cache.RedisCache",
#         "LOCATION": os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/1"),
#         "OPTIONS": {
#             "CLIENT_CLASS": "django_redis.client.DefaultClient",
#         }
#     }
# }

# ----------------------
# Cacheops Configuration
# ----------------------
CACHEOPS = {
    "*.*": {"ops": "all", "timeout": 60 * 60},
}

# ----------------------
# Site Framework
# ----------------------
SITE_ID = 1

# ----------------------
# Logging Configuration
# ----------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{levelname} {asctime} {module} {process:d} {thread:d} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
    "django": {
        "handlers": ["console"],
        "level": "INFO",
        "propagate": False,
    },
}

# ----------------------
# SEO Meta Tags
# ----------------------
META_USE_SITES = True
META_USE_OG_PROPERTIES = True
META_USE_TWITTER_PROPERTIES = True

SOCIAL_META_APP_NAME = "Premier School CMS"

# ----------------------
# Email Configuration (optional)
# ----------------------
EMAIL_BACKEND = os.environ.get(
    "EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend"
)
EMAIL_HOST = os.environ.get("EMAIL_HOST", "smtp.gmail.com")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", 587))
EMAIL_USE_TLS = os.environ.get("EMAIL_USE_TLS", "True") == "True"
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "noreply@school.edu")

# ----------------------
# Django Unfold Admin Configuration
# ----------------------
from django.templatetags.static import static
from django.urls import reverse_lazy

UNFOLD = {
    "SITE_TITLE": "AVN Admin",
    "SITE_HEADER": "Adarsh Vidya Niketan",
    "SITE_SUBHEADER": "Higher Secondary School - Administration",
    "SITE_URL": "/",
    "SITE_ICON": {
        "light": lambda request: static("favicon-32x32.png"),
        "dark": lambda request: static("favicon-32x32.png"),
    },
    "SITE_LOGO": {
        "light": lambda request: static("android-chrome-192x192.png"),
        "dark": lambda request: static("android-chrome-192x192.png"),
    },
    "SITE_SYMBOL": "school",  # Material symbol
    "SITE_FAVICONS": [
        {
            "rel": "icon",
            "sizes": "32x32",
            "type": "image/png",
            "href": lambda request: static("favicon-32x32.png"),
        },
    ],
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "ENVIRONMENT": "cms.admin.environment_callback",
    "DASHBOARD_CALLBACK": "cms.admin.dashboard_callback",
    "LOGIN": {
        "image": lambda request: static("og-image.png"),
    },
    "STYLES": [
        lambda request: static("css/admin-custom.css") + "?v=1.0.4",
    ],
    "SCRIPTS": [
        lambda request: static("js/admin-lightbox.js"),
        lambda request: static("js/admin-upload-preview.js"),
    ],
    "COLORS": {
        "primary": {
            "50": "240 249 255",   # Very light blue
            "100": "224 242 254",
            "200": "186 230 253",
            "300": "125 211 252",
            "400": "56 189 248",
            "500": "0 82 204",     # Primary brand color #0052cc
            "600": "0 65 163",
            "700": "0 52 130",
            "800": "0 42 107",
            "900": "0 31 81",
            "950": "0 20 52",
        },
    },
    "EXTENSIONS": {
        "modeltranslation": {
            "flags": {
                "en": "🇺🇸",
                "ne": "🇳🇵",
            },
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": True,
        "navigation": [
            {
                "title": "Dashboard",
                "separator": False,
                "collapsible": False,
                "items": [
                    {
                        "title": "Dashboard",
                        "icon": "dashboard",
                        "link": reverse_lazy("admin:index"),
                    },
                ],
            },
            {
                "title": "Content Management",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Posts",
                        "icon": "article",
                        "link": reverse_lazy("admin:cms_post_changelist"),
                    },
                    {
                        "title": "Notices",
                        "icon": "campaign",
                        "link": reverse_lazy("admin:cms_notice_changelist"),
                    },
                    {
                        "title": "Events",
                        "icon": "event",
                        "link": reverse_lazy("admin:cms_event_changelist"),
                    },
                    {
                        "title": "Gallery",
                        "icon": "photo_library",
                        "link": reverse_lazy("admin:cms_galleryalbum_changelist"),
                    },
                ],
            },
            {
                "title": "School",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Staff",
                        "icon": "groups",
                        "link": reverse_lazy("admin:cms_staff_changelist"),
                    },
                    {
                        "title": "Courses",
                        "icon": "school",
                        "link": reverse_lazy("admin:cms_course_changelist"),
                    },
                    {
                        "title": "FAQ",
                        "icon": "help",
                        "link": reverse_lazy("admin:cms_faq_changelist"),
                    },
                ],
            },
            {
                "title": "Engagement",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Admissions",
                        "icon": "assignment",
                        "link": reverse_lazy("admin:cms_admissionform_changelist"),
                    },
                    {
                        "title": "Contact Messages",
                        "icon": "mail",
                        "link": reverse_lazy("admin:cms_contactmessage_changelist"),
                    },
                    {
                        "title": "Testimonials",
                        "icon": "format_quote",
                        "link": reverse_lazy("admin:cms_testimonial_changelist"),
                    },
                    {
                        "title": "Newsletter",
                        "icon": "newspaper",
                        "link": reverse_lazy("admin:cms_newsletter_changelist"),
                    },
                ],
            },
            {
                "title": "Settings",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Site Config",
                        "icon": "settings",
                        "link": reverse_lazy("admin:cms_siteconfig_changelist"),
                    },
                    {
                        "title": "Hero Images",
                        "icon": "image",
                        "link": reverse_lazy("admin:cms_heroimage_changelist"),
                    },
                    {
                        "title": "SEO Settings",
                        "icon": "search",
                        "link": reverse_lazy("admin:cms_seometatags_changelist"),
                    },
                ],
            },
        ],
    },
    "TABS": [],
}