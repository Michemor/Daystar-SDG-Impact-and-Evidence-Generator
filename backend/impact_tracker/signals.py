import logging

from django.contrib.contenttypes.models import ContentType
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from services.classifier import classifier
from .dashboard_cache import invalidate_summary
from .models import Activity, Department, Project, Publication, Researcher, SDG, SDGClassification

logger = logging.getLogger("sdg.classifier")


@receiver(post_save, sender=Project)
@receiver(post_save, sender=Publication)
@receiver(post_save, sender=Activity)
def auto_classify_entity(sender, instance, raw=False, **kwargs):
    if raw:
        return

    text = f"{instance.title} {instance.abstract} {instance.raw_metadata.get('raw_text', '')}"
    matches = {match["sdg"]: match for match in classifier.classify(text)}
    logger.debug("Classified record type=%s id=%s matches=%d", sender._meta.model_name, instance.pk, len(matches))
    content_type = ContentType.objects.get_for_model(sender)
    tags = SDGClassification.objects.filter(content_type=content_type, object_id=instance.pk)
    automatic = tags.filter(is_validated=False, method__in=("Keyword", "AI (Keyword)"))
    automatic.exclude(sdg_id__in=matches).delete()
    existing = {tag.sdg_id: tag for tag in tags}
    for goal_id, match in matches.items():
        tag = existing.get(goal_id)
        if tag and (tag.is_validated or tag.method not in ("Keyword", "AI (Keyword)")):
            continue
        SDG.objects.get_or_create(id=goal_id, defaults={"name": f"SDG {goal_id}"})
        tags.update_or_create(sdg_id=goal_id, defaults={
            "content_type": content_type,
            "object_id": instance.pk,
            "confidence_score": match["score"],
            "method": "Keyword",
            "justification": match["justification"],
        })


@receiver(post_delete, sender=Project)
@receiver(post_delete, sender=Publication)
@receiver(post_delete, sender=Activity)
def remove_entity_tags(sender, instance, **kwargs):
    SDGClassification.objects.filter(
        content_type=ContentType.objects.get_for_model(sender), object_id=instance.pk,
    ).delete()


@receiver(post_save, sender=Project)
@receiver(post_save, sender=Publication)
@receiver(post_save, sender=Activity)
@receiver(post_save, sender=Department)
@receiver(post_save, sender=Researcher)
@receiver(post_save, sender=SDG)
@receiver(post_save, sender=SDGClassification)
@receiver(post_delete, sender=Project)
@receiver(post_delete, sender=Publication)
@receiver(post_delete, sender=Activity)
@receiver(post_delete, sender=Department)
@receiver(post_delete, sender=Researcher)
@receiver(post_delete, sender=SDG)
@receiver(post_delete, sender=SDGClassification)
def clear_dashboard_summary(sender, using, raw=False, **kwargs):
    if not raw:
        invalidate_summary(using)
