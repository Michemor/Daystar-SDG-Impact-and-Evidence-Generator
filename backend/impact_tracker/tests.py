from django.test import TestCase
from unittest.mock import patch, MagicMock
from impact_tracker.models import Project, SDGClassification, SDG, Department
from services.classifier import classifier
from services.scraper import AcademicScraper

class ClassifierTest(TestCase):
    def test_classifier_logic(self):
        text = "This project aims to reduce poverty and improve income for rural farmers."
        results = classifier.classify(text)
        
        # Should detect SDG 1 (Poverty) and maybe SDG 2 (Agriculture/Hunger)
        sdg_ids = [r['sdg'] for r in results]
        self.assertIn(1, sdg_ids)
        self.assertTrue(any(r['score'] > 0.2 for r in results))
        print(f"Classifier Results: {results}")

class SignalTest(TestCase):
    def setUp(self):
        self.dept = Department.objects.create(name="Test Dept")

    def test_auto_classification_on_save(self):
        # Create a project with keywords in abstract
        project = Project.objects.create(
            title="Clean Water Initiative",
            abstract="Developing new filtration systems for safe drinking water and sanitation.",
            department=self.dept
        )
        
        # Check if SDG 6 (Water) was auto-assigned
        classifications = SDGClassification.objects.filter(object_id=project.id)
        self.assertTrue(classifications.exists())
        
        sdgs = [c.sdg.id for c in classifications]
        self.assertIn(6, sdgs) # SDG 6: Clean Water
        print(f"Auto-Classified SDGs: {sdgs}")

class ScraperTest(TestCase):
    @patch('services.scraper.fetch_url')
    def test_scrape_department(self, mock_fetch):
        # Mock HTML response
        mock_html = """
        <html>
            <body>
                <h1>Research & Projects</h1>
                <ul>
                    <li><a href="/project1">AI for Health</a></li>
                    <li><a href="/project2">Sustainable Energy</a></li>
                </ul>
            </body>
        </html>
        """
        mock_fetch.return_value = mock_html
        
        scraper = AcademicScraper()
        projects = scraper.scrape_department_page("http://test.com", "Test Dept")
        
        self.assertEqual(len(projects), 2)
        self.assertEqual(projects[0]['title'], "AI for Health")
        self.assertEqual(projects[1]['title'], "Sustainable Energy")
