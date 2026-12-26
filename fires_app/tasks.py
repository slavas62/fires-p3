import logging
from celery import shared_task
from fires_app.loader import ModisDBLoader, ViirsDBLoader
from fires_app.models import SiteConfiguration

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
