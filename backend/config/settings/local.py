from .base import *

DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1']

# Additional installed apps for local development (e.g., django-debug-toolbar)
INSTALLED_APPS += [
    'debug_toolbar',
]

# Debug toolbar middleware
MIDDLEWARE += [
    'debug_toolbar.middleware.DebugToolbarMiddleware',
]

# Internal IPs for debug toolbar
INTERNAL_IPS = [
    '127.0.0.1',
]

# CORS_ALLOWED_ORIGINS for local frontend
# Make sure to adjust this to your Vue.js admin panel's development URL
CORS_ALLOWED_ORIGINS = [
    "http://localhost:8080", # Default Vue.js dev server
    "http://127.0.0.1:8080",
]

# DATABASES settings can be overridden here if needed for local,
# but base.py already points to DATABASE_URL env var, which is good.
# For local, your .env will define the DATABASE_URL.
# Example: DATABASE_URL=postgres://user:password@localhost:5432/blume_dev