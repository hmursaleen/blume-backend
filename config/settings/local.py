from .base import *

DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1']

# Additional installed apps for local development
INSTALLED_APPS += [
    'debug_toolbar',
    'drf_yasg', # Add drf-yasg for local API docs
]

# Debug toolbar middleware
MIDDLEWARE += [
    'debug_toolbar.middleware.DebugToolbarMiddleware',
]

# Internal IPs for debug toolbar
INTERNAL_IPS = [
    '127.0.0.1',
]

# Allow all origins for local development for simplicity
CORS_ALLOW_ALL_ORIGINS = True

# DATABASES settings can be overridden here if needed for local,
# but base.py already points to DATABASE_URL env var, which is good.
# For local, your .env will define the DATABASE_URL.
# Example: DATABASE_URL=postgres://user:password@localhost:5432/blume_dev

# Email Backend for Local Development
# Prints emails to the console instead of sending them
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
