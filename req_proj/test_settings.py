from .settings import *

# Изолированная база тестов: PostgreSQL и рабочие данные не затрагиваются.
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}}
PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']
