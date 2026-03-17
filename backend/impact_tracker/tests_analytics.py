from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from impact_tracker.models import Project, Department, SDG, SDGClassification
from django.contrib.contenttypes.models import ContentType

class AnalyticsViewTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.dept = Department.objects.create(name="Computer Science")
        self.sdg1 = SDG.objects.create(id=1, name="No Poverty", color_code="#E5243B")
        self.sdg2 = SDG.objects.create(id=2, name="Zero Hunger", color_code="#DDA63A")
        
        # Create Projects
        p1 = Project.objects.create(title="Project A", department=self.dept)
        p2 = Project.objects.create(title="Project B", department=self.dept)
        
        # Classify
        ct = ContentType.objects.get_for_model(Project)
        SDGClassification.objects.create(
            sdg=self.sdg1, content_type=ct, object_id=p1.id, confidence_score=0.9
        )
        SDGClassification.objects.create(
            sdg=self.sdg1, content_type=ct, object_id=p2.id, confidence_score=0.8
        )

    def test_overall_impact(self):
        url = reverse('analytics-overall')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['total_projects'], 2)
        self.assertEqual(response.data['active_departments'], 1)

    def test_sdg_distribution(self):
        url = reverse('analytics-sdg')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        # Should have 1 entry for SDG 1 with count 2
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['sdg_id'], 1)
        self.assertEqual(response.data[0]['count'], 2)

    def test_department_impact(self):
        url = reverse('analytics-dept')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], "Computer Science")
        self.assertEqual(response.data[0]['project_count'], 2)
