from django.db import transaction
from django.test import TestCase, TransactionTestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient
from impact_tracker.models import Project, Publication, Department, SDG, SDGClassification
from django.contrib.contenttypes.models import ContentType

class AnalyticsViewTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.dept = Department.objects.create(name="Computer Science")
        self.sdg1 = SDG.objects.get(pk=1)
        self.sdg2 = SDG.objects.get(pk=2)
        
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

    def test_publication_classification_counts_each_published_record_once(self):
        reviewed = Publication.objects.create(title="Alpha")
        suggested = Publication.objects.create(title="Beta")
        Publication.objects.create(title="Gamma")
        pending = Publication.objects.create(title="Delta", is_published=False)
        content_type = ContentType.objects.get_for_model(Publication)
        for publication, goal, validated in [
            (reviewed, self.sdg1, True),
            (reviewed, self.sdg2, False),
            (suggested, self.sdg1, False),
            (pending, self.sdg2, True),
        ]:
            SDGClassification.objects.create(
                sdg=goal, content_type=content_type, object_id=publication.pk,
                confidence_score=0.8, is_validated=validated,
            )

        data = self.client.get(reverse("analytics-overall")).data
        self.assertEqual(data["publication_classification"], {
            "reviewed": 1, "suggested_only": 1, "untagged": 1,
        })
        self.assertEqual(data["sdgs"][0]["publication_count"], 2)
        self.assertEqual(data["sdgs"][1]["publication_count"], 1)

    def test_department_impact(self):
        url = reverse('analytics-dept')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], "Computer Science")
        self.assertEqual(response.data[0]['project_count'], 2)


@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                                      "LOCATION": "dashboard-summary-test"}})
class DashboardSummaryCacheTest(TransactionTestCase):
    def test_committed_publication_changes_invalidate_the_cached_summary(self):
        list_url = reverse("analytics-overall")
        draft = Publication.objects.create(title="Draft", is_published=False)
        self.assertEqual(self.client.get(list_url).json()["total_publications"], 0)
        with self.assertNumQueries(0):
            self.assertEqual(self.client.get(list_url).json()["total_publications"], 0)

        with transaction.atomic():
            draft.is_published = True
            draft.save(update_fields=["is_published"])

        self.assertEqual(self.client.get(list_url).json()["total_publications"], 1)
        draft.delete()
        self.assertEqual(self.client.get(list_url).json()["total_publications"], 0)
