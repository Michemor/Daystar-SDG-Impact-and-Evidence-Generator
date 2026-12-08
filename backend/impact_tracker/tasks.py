from celery import shared_task
from django.core.management import call_command


@shared_task
def scrape_department_task(url, dept_name):
    call_command("scrape_department", url, dept=dept_name)


@shared_task
def import_daystar_task(limit=25):
    call_command("import_daystar", limit=limit)
