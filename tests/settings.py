SECRET_KEY = "test"
ALLOWED_HOSTS = ["testserver"]
INSTALLED_APPS = ["shiplico_django"]
MIDDLEWARE = ["django.middleware.csrf.CsrfViewMiddleware"]
ROOT_URLCONF = "tests.urls"
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
SHIPLICO_KEY = "shiplico_test"
SHIPLICO_WEBHOOK_SECRET = "whsec_MfKQ9r8GKYqrTwjUPD8ILPZIo2LaLaSw"
