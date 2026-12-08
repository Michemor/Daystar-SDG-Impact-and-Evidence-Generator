from collections import Counter
import time
from uuid import UUID

import requests
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction
from django.db.models import Q

from impact_tracker.models import Publication
from services.daystar_repository import publication_metadata, search_page


class Command(BaseCommand):
    help = "Import public Daystar repository records into the staff publication queue."

    def add_arguments(self, parser):
        parser.add_argument("--collection", type=UUID, help="Use a Daystar collection instead of the article search.")
        parser.add_argument("--limit", type=int, default=25, help="Maximum number of source hits to inspect.")
        parser.add_argument("--dry-run", action="store_true", help="Inspect source metadata without database writes.")

    def handle(self, *args, **options):
        limit = options["limit"]
        if not 1 <= limit <= 1000:
            raise CommandError("--limit must be between 1 and 1000.")
        size = min(limit, 50)
        counts = Counter()
        inspected = 0
        page = 0
        self.stdout.write(f"Starting Daystar import limit={limit} dry_run={options['dry_run']}")
        self.stdout.flush()
        try:
            while inspected < limit:
                self.stdout.write(f"Fetching Daystar metadata page {page + 1}")
                self.stdout.flush()
                hits, total_pages = search_page(page, size, options["collection"])
                for hit in hits[:limit - inspected]:
                    inspected += 1
                    try:
                        record = publication_metadata(hit)
                        result = self.store(record, options["dry_run"]) if record else "skipped"
                        counts[result] += 1
                        if record and options["dry_run"]:
                            self.stdout.write(f"{result}: {record['type']} {record['url']}")
                    except (KeyError, TypeError, ValueError, IntegrityError) as error:
                        counts["failed"] += 1
                        self.stderr.write(f"Record {inspected} could not be imported ({type(error).__name__}).")
                page += 1
                self.stdout.write(f"Page {page} complete, {inspected} source records inspected")
                self.stdout.flush()
                if not hits or page >= total_pages or inspected >= limit:
                    break
                time.sleep(1)
        except (requests.RequestException, KeyError, TypeError, ValueError) as error:
            raise CommandError(f"Daystar source failed on page {page + 1} after {inspected} hits: {error}") from error
        self.stdout.write(
            f"Inspected {inspected}: " + ", ".join(
                f"{key}={counts[key]}" for key in ("added", "updated", "unchanged", "skipped", "failed")
            )
        )
        if counts["failed"]:
            raise CommandError("Some records failed. Successful imports can be safely retried.")

    @staticmethod
    @transaction.atomic
    def store(record, dry_run):
        identifier = record["source_identifier"]
        publication = Publication.objects.select_for_update().filter(source_identifier=identifier).first()
        aliases = Q(url=record["url"])
        if record["doi"]:
            aliases |= Q(doi__iexact=record["doi"])
        duplicates = Publication.objects.filter(aliases)
        if publication:
            duplicates = duplicates.exclude(pk=publication.pk)
        if duplicates.exists():
            return "skipped"

        if publication:
            if all(getattr(publication, key) == value for key, value in record.items()):
                return "unchanged"
            if not dry_run:
                for key, value in record.items():
                    setattr(publication, key, value)
                publication.is_published = False
                publication.save()
            return "updated"
        if not dry_run:
            Publication.objects.create(**record, is_published=False)
        return "added"
