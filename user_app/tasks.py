from celery import shared_task
from .services import delete_old_resources

@shared_task
def delete_old_resources_task():
    delete_old_resources()