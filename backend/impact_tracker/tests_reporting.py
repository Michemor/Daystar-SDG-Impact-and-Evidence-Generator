from django.test import TestCase
from django.contrib.auth import get_user_model
from unittest.mock import patch
from django.urls import reverse
from rest_framework.test import APIClient
from impact_tracker.models import Project, Department

class ReportingViewTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.dept = Department.objects.create(name="Communication")
        Project.objects.create(title="Media Impact", department=self.dept)

    def test_report_requires_authentication(self):
        response = self.client.get(reverse('generate-report'))
        self.assertEqual(response.status_code, 401)

    @patch('impact_tracker.api.reporting.ReportService.generate_impact_report', return_value=b'%PDF-test')
    def test_generate_report(self, generate):
        self.client.force_authenticate(get_user_model().objects.create_user(username='report-reader'))
        url = reverse('generate-report')
        response = self.client.get(url, {'department_id': self.dept.id})
        generate.assert_called_once_with(str(self.dept.id))
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertTrue(len(response.content) > 0)
        self.assertTrue(response.has_header('Content-Disposition'))
