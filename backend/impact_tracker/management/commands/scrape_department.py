from django.core.management.base import BaseCommand
from services.scraper import AcademicScraper
from impact_tracker.models import Project, Department

class Command(BaseCommand):
    help = 'Scrapes a department website for projects'

    def add_arguments(self, parser):
        parser.add_argument('url', type=str, help='URL to scrape')
        parser.add_argument('--dept', type=str, default='General', help='Department Name')

    def handle(self, *args, **options):
        url = options['url']
        dept_name = options['dept']
        
        self.stdout.write(f"Scraping {url} for {dept_name}...")
        
        scraper = AcademicScraper()
        dept, _ = Department.objects.get_or_create(name=dept_name)
        
        projects = scraper.scrape_department_page(url, dept_name)
        
        for p_data in projects:
            # 1. Fetch details
            details = scraper.extract_details(p_data['url'])
            if not details:
                continue
                
            metadata = {
                'title': details['title'],
                'abstract': details['abstract'],
                'raw_metadata': details,
                'department': dept,
            }
            project, created = Project.objects.get_or_create(
                url=p_data['url'], defaults={**metadata, 'is_published': False},
            )
            action = "Created" if created else "Unchanged"
            if not created and any(getattr(project, field) != value for field, value in metadata.items()):
                for field, value in metadata.items():
                    setattr(project, field, value)
                project.is_published = False
                project.save()
                action = "Updated"
            self.stdout.write(f"{action}: {project.title}")
            
        self.stdout.write(self.style.SUCCESS('Scraping Complete'))
