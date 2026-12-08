from unittest.mock import patch

from django.contrib.contenttypes.models import ContentType
from django.core.management import call_command
from django.test import TestCase

from impact_tracker.models import Publication, SDGClassification


def hit(handle, title, description, kind="Article", doi="10.1234/example"):
    fields = {
        "dc.type": kind,
        "dc.description.abstract": description,
        "dc.identifier.doi": doi,
        "dc.contributor.author": "Jane Example",
        "dc.date.issued": "2024-02",
    }
    return {"_embedded": {"indexableObject": {
        "handle": handle, "name": title,
        "metadata": {key: [{"value": value}] for key, value in fields.items()},
    }}}


class DaystarImportTest(TestCase):
    def test_import_review_and_metrics_follow_public_visibility(self):
        article = hit("123456789/1", "Water initiative", "Sanitation and water")
        other = hit("123456789/2", "Exam", "", "Exam Paper")
        with patch("impact_tracker.management.commands.import_daystar.search_page", return_value=([article, other], 1)):
            call_command("import_daystar", dry_run=True)
            self.assertFalse(Publication.objects.exists())
            call_command("import_daystar")
            call_command("import_daystar")

        publication = Publication.objects.get()
        self.assertEqual(publication.type, "journal")
        self.assertEqual(publication.year, 2024)
        self.assertIsNone(publication.date)
        self.assertFalse(publication.is_published)
        self.assertEqual(self.client.get("/api/publications/").json()["count"], 0)
        self.assertEqual(self.client.get(f"/api/publications/{publication.pk}/").status_code, 404)
        self.assertEqual(self.client.get("/api/analytics/overall/").json()["total_publications"], 0)

        publication.is_published = True
        publication.save()
        payload = self.client.get("/api/publications/?sdg=6&search=Jane&year=2024").json()
        self.assertEqual(payload["count"], 1)
        record = payload["results"][0]
        self.assertEqual(record["doi"], "10.1234/example")
        self.assertIn("keywords", record["sdg_classifications"][0]["evidence"])
        self.assertEqual(self.client.get("/api/analytics/overall/").json()["sdgs"][5]["publication_count"], 1)

    def test_changed_import_replaces_automatic_tags_and_preserves_review(self):
        article = hit("123456789/1", "Water and health", "Sanitation and disease")
        with patch("impact_tracker.management.commands.import_daystar.search_page", return_value=([article], 1)):
            call_command("import_daystar")

        publication = Publication.objects.get()
        tags = SDGClassification.objects.filter(
            content_type=ContentType.objects.get_for_model(Publication), object_id=publication.pk,
        )
        tags.filter(sdg_id=3).update(is_validated=True)
        publication.is_published = True
        publication.save()

        edited = hit("123456789/1", "Library", "Education and literacy")
        duplicate = hit("123456789/2", "Duplicate", "Education and literacy")
        with patch("impact_tracker.management.commands.import_daystar.search_page", return_value=([edited, duplicate], 1)):
            call_command("import_daystar")

        publication.refresh_from_db()
        self.assertFalse(publication.is_published)
        self.assertEqual(Publication.objects.count(), 1)
        self.assertEqual(set(tags.values_list("sdg_id", flat=True)), {3, 4})
        self.assertTrue(tags.get(sdg_id=3).is_validated)
