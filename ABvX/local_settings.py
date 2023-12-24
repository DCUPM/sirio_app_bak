# local_settings.py

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = [
    'localhost',
    '192.168.1.114',
]

CORS_ALLOWED_ORIGINS = [
    'http://localhost',
    'http://192.168.1.114',  # Corresponds with flutter's baseURL (Client)
]


# Database
# https://docs.djangoproject.com/en/4.2/ref/settings/#databases


DATABASES = {
    'default': {
        #        'ENGINE': 'django.db.backends.sqlite3',
        #        'NAME': BASE_DIR / 'db.sqlite3',
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'abv2_mysql_db',
        'USER': 'admin',
        'PASSWORD': '1qaz2wsx3edc4rfv',
        'HOST': '127.0.0.1',
        'PORT': '3306',
        'OPTIONS': {
            'read_default_file': "../mysqlConfig.cnf",
        },
    }
}
