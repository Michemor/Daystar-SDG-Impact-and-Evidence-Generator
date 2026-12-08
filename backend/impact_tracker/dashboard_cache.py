from django.core.cache import cache
from django.db import transaction

GENERATION_KEY = "sdg-dashboard-summary:v1"
SUMMARY_TIMEOUT = 60


def invalidate_summary(using):
    transaction.on_commit(lambda: cache.delete(GENERATION_KEY), using=using)
