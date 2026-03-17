from celery import shared_task
from django.core.management import call_command
from services.scraper import AcademicScraper
from impact_tracker.models import Project, Department
import logging

logger = logging.getLogger(__name__)

@shared_task
def scrape_department_task(url, dept_name):
    """
    Celery task to scrape a department in the background.
    """
    logger.info(f"Starting background scrape for {dept_name} at {url}")
    
    # We can reuse the logic from the management command or the scraper service directly.
    # Using the service directly allows finer control and logging here.
    
    scraper = AcademicScraper()
    dept, _ = Department.objects.get_or_create(name=dept_name)
    
    projects = scraper.scrape_department_page(url, dept_name)
    count = 0
    
    for p_data in projects:
        try:
            details = scraper.extract_details(p_data['url'])
            if not details:
                continue
                
            project, created = Project.objects.update_or_create(
                url=p_data['url'],
                defaults={
                    'title': details['title'],
                    'abstract': details['abstract'],
                    'raw_metadata': details,
                    'department': dept
                }
            )
            if created:
                count += 1
        except Exception as e:
            logger.error(f"Failed to scrape project {p_data['url']}: {e}")

    logger.info(f"Completed scrape for {dept_name}. Added {count} new projects.")
    return f"Scraped {count} projects for {dept_name}"

@shared_task
def scheduled_scrape_all():
    """
    Periodic task to scrape all known departments.
    This would be configured in the Celery beat schedule.
    """
    # Example hardcoded list, in production this could come from a database model
    targets = [
        ("https://daystar.ac.ke/research/cs", "Computer Science"),
        ("https://daystar.ac.ke/research/comms", "Communication"),
    ]
    
    for url, dept in targets:
        scrape_department_task.delay(url, dept)
