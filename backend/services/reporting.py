from django.template.loader import render_to_string
from django.conf import settings
import os
from impact_tracker.models import Project, Publication, Activity, Department, SDG

class ReportService:
    def generate_impact_report(self, department_id=None):
        """
        Generates a PDF impact report.
        """
        from weasyprint import HTML

        # Fetch Context Data
        context = self._get_report_context(department_id)
        
        # Render HTML
        # In a real app, we would have a template file. 
        # For this foundation, we'll use an inline string or create a temp template.
        html_string = render_to_string('reports/impact_report.html', context)
        
        # Generate PDF
        pdf_file = HTML(string=html_string).write_pdf()
        return pdf_file

    def _get_report_context(self, department_id):
        if department_id:
            dept = Department.objects.get(id=department_id)
            projects = Project.objects.filter(department=dept, is_published=True)
            publications = Publication.objects.filter(department=dept, is_published=True)
            title = f"Impact Report: {dept.name}"
        else:
            projects = Project.objects.filter(is_published=True)
            publications = Publication.objects.filter(is_published=True)
            title = "University-Wide Impact Report"

        return {
            'title': title,
            'projects': projects,
            'publications': publications,
            'project_count': projects.count(),
            'publication_count': publications.count(),
            'sdgs': SDG.objects.all(),
        }
