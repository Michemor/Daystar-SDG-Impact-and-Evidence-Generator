from unittest.mock import patch

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from rest_framework.test import APIClient

from impact_tracker.admin import EntrySubmissionAdmin
from impact_tracker.models import EntrySubmission, Project, Publication, Researcher, SDGClassification
from impact_tracker.serializers import PublicPublicationSerializer


class PublicDashboardAccessTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.credentials = {"username": "contributor", "password": "Impact-demo!voice-73"}

    def sign_in(self):
        response = self.client.post("/api/accounts/register/", self.credentials, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertNotIn("password", response.data)
        response = self.client.post("/api/token/", self.credentials, format="json")
        self.assertEqual(response.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")

    def test_public_reads_omit_private_fields(self):
        researcher = Researcher.objects.create(first_name="Jane", email="private@example.com")
        Project.objects.create(title="Public project", principal_investigator=researcher,
                               raw_metadata={"email": researcher.email})
        response = self.client.get("/api/projects/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["results"][0]["lead_author_name"], "Jane")
        self.assertNotContains(response, researcher.email)
        self.assertNotContains(self.client.get("/api/researchers/"), researcher.email)

    def test_publication_serializer_loads_page_classifications_in_one_query(self):
        tagged = Publication.objects.create(title="Tagged publication")
        Publication.objects.create(title="Untagged publication")
        SDGClassification.objects.create(
            content_object=tagged, sdg_id=6, method="Keyword",
            confidence_score=0.8, justification="Clean water",
        )
        page = list(Publication.objects.select_related("department").prefetch_related("authors").order_by("pk"))
        with self.assertNumQueries(1):
            records = PublicPublicationSerializer(page, many=True).data
        self.assertEqual(records[0]["sdg_classifications"][0]["sdg"], 6)
        self.assertEqual(records[1]["sdg_classifications"], [])

    def test_compact_publication_pages_and_full_record_detail(self):
        Publication.objects.bulk_create([
            Publication(title=f"Publication {index}", abstract="Full description")
            for index in range(21)
        ])
        catalogue = self.client.get("/api/publications/?view=catalogue").json()
        self.assertEqual(catalogue["count"], 21)
        self.assertEqual(len(catalogue["results"]), 20)
        self.assertIsNotNone(catalogue["next"])
        recent = self.client.get("/api/publications/?view=recent").json()
        self.assertEqual(len(recent["results"]), 5)
        first = recent["results"][0]
        self.assertNotIn("abstract", first)
        detail = self.client.get(f"/api/publications/{first['id']}/").json()
        self.assertEqual(detail["abstract"], "Full description")

    def test_signup_rejects_weak_password(self):
        response = self.client.post("/api/accounts/register/", {
            "username": "weak-password", "password": "password",
        }, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertFalse(get_user_model().objects.filter(username="weak-password").exists())

    def test_submission_is_private_until_staff_approval(self):
        data = {
            "title": "Clean water initiative", "description": "Improve sanitation",
            "activity_type": "project", "lead_author_username": "Jane",
            "lead_author_email": "private@example.com", "user_agreed": True,
            "status": "approved",
        }
        self.assertEqual(self.client.post("/api/submissions/", data).status_code, 401)
        self.sign_in()
        self.assertEqual(self.client.get("/api/accounts/me/").status_code, 200)
        self.assertEqual(self.client.post("/api/projects/", {"title": "Direct edit"}).status_code, 403)
        self.assertEqual(self.client.get("/api/classifications/").status_code, 403)

        preview = self.client.post("/api/submissions/preview/", data)
        self.assertEqual(preview.status_code, 200)
        self.assertIn(6, [match["sdg_goal"] for match in preview.data["sdg_impacts"]])
        response = self.client.post("/api/submissions/", data, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], EntrySubmission.Status.PENDING)
        self.assertFalse(Project.objects.exists())
        self.assertEqual(self.client.get("/api/submissions/").status_code, 405)

        moderator = get_user_model().objects.create_superuser(username="moderator")
        request = RequestFactory().post("/admin/impact_tracker/entrysubmission/")
        request.user = moderator
        submission_admin = EntrySubmissionAdmin(EntrySubmission, admin.site)
        with patch.object(submission_admin, "message_user"):
            submission_admin.approve(request, EntrySubmission.objects.all())
            submission_admin.approve(request, EntrySubmission.objects.all())

        self.client.credentials()
        response = self.client.get("/api/projects/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["title"], data["title"])
        self.assertNotContains(response, data["lead_author_email"])
        self.assertEqual(EntrySubmission.objects.get().status, EntrySubmission.Status.APPROVED)
