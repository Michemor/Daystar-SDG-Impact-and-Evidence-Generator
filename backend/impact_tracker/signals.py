from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from .models import Project, Publication, SDGClassification, SDG, Activity
from services.classifier import classifier

@receiver(post_save, sender=Project)
@receiver(post_save, sender=Publication)
@receiver(post_save, sender=Activity)
def auto_classify_entity(sender, instance, created, **kwargs):
    """
    Triggered when an ImpactEntity is saved.
    Runs the LightweightClassifier and creates SDGClassification entries.
    """
    if not created and not instance.raw_metadata:
        # Avoid re-classifying on every minor edit unless explicitly requested
        # For now, we only classify on creation or if force-triggered
        return

    # Combine text for classification
    full_text = f"{instance.title} {instance.abstract} {instance.raw_metadata.get('raw_text', '')}"
    
    results = classifier.classify(full_text)
    
    content_type = ContentType.objects.get_for_model(instance)
    
    for res in results:
        sdg_id = res['sdg']
        score = res['score']
        evidence = res['justification']
        
        # Ensure SDG exists (lazy loading)
        sdg, _ = SDG.objects.get_or_create(id=sdg_id, defaults={'name': f"SDG {sdg_id}"})
        
        SDGClassification.objects.update_or_create(
            sdg=sdg,
            content_type=content_type,
            object_id=instance.id,
            defaults={
                'confidence_score': score,
                'method': 'AI (Keyword)',
                'justification': evidence
            }
        )
