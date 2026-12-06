from celery import shared_task

from . import services


@shared_task
def verificar_atrasos():
    """US 4.3: corre de hora a hora no Worker (CELERY_BEAT_SCHEDULE)."""
    services.verificar_atrasos()
