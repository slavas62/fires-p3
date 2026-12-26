import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fires.settings')

app = Celery('fires')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

app.conf.beat_schedule = {
    # Чётные часы по Москве: 00:00, 02:00, ..., 22:00
    'update-modis': {
        'task': 'fires_app.tasks.modis_update_task',
        'schedule': crontab(minute=0, hour='*/2'),
    },
    # Нечётные часы по Москве: 01:00, 03:00, ..., 23:00
    'update-viirs': {
        'task': 'fires_app.tasks.viirs_update_task',
        'schedule': crontab(minute=0, hour='1-23/2'),
    },
    # Ежедневно в 03:30 по Москве: удаление записей старше 100 дней
    'cleanup-old-fires-daily': {
        'task': 'fires_app.tasks.cleanup_old_fires_task',
        'schedule': crontab(hour=3, minute=30),
        'kwargs': {'days': 100},
    },
}

app.conf.timezone = 'Europe/Moscow'
app.conf.enable_utc = False
