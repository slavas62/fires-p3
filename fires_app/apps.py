from django.apps import AppConfig


class MyAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'fires_app'
    verbose_name = 'Приложение "Пожары"'  # Это название отобразится в админке

