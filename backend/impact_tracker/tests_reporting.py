from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from impact_tracker.models import Project, Department

class ReportingViewTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.dept = Department.objects.create(name="Communication")
        Project.objects.create(title="Media Impact", department=self.dept)

    def test_generate_report(self):
        url = reverse('generate-report')
        response = self.client.get(url, {'department_id': self.dept.id})
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertTrue(len(response.content) > 0)
        self.assertTrue(response.has_header('Content-Disposition'))
