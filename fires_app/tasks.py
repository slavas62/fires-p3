import logging
from celery import shared_task
from fires_app.loader import ModisDBLoader, ViirsDBLoader
from fires_app.models import SiteConfiguration
from django.utils import timezone
from fires_app.models import FireModis, FireViirs
from datetime import datetime, timedelta, timezone

logger = logging.getLogger('update.main_updater')


def _run_update(loader_cls, url, label):
    if not url:
        logger.warning('%s updater skipped: empty URL in SiteConfiguration', label)
        return 0

    logger.info('Start %s update', label)
    try:
        return loader_cls().update(url)
    except Exception:
        logger.exception('%s updater error', loader_cls.__name__)
        raise


@shared_task(
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={'max_retries': 3},
    soft_time_limit=300,
    time_limit=360,
)
def modis_update_task():
    url = SiteConfiguration.get_solo().url_modis
    return _run_update(ModisDBLoader, url, 'MODIS')


@shared_task(
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={'max_retries': 3},
    soft_time_limit=300,
    time_limit=360,
)
def viirs_update_task():
    url = SiteConfiguration.get_solo().url_viirs
    return _run_update(ViirsDBLoader, url, 'VIIRS')


@shared_task
def cleanup_old_fires_task(days):
    now_utc_naive = datetime.now(timezone.utc).replace(tzinfo=None)
    cutoff = now_utc_naive - timedelta(days=days)
    modis_deleted, _ = FireModis.objects.filter(date__lt=cutoff).delete()
    viirs_deleted, _ = FireViirs.objects.filter(date__lt=cutoff).delete()
    logger.info(
        'Cleanup older than %s days done: MODIS=%s, VIIRS=%s',
        days,
        modis_deleted,
        viirs_deleted,
    )
    return {'modis_deleted': modis_deleted, 'viirs_deleted': viirs_deleted}
