from django.conf import settings
from django.db import models
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.contrib.postgres.fields import ArrayField
from django.contrib.postgres.indexes import GinIndex
from django.contrib.postgres.search import SearchVectorField
from simple_history.models import HistoricalRecords

class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class Department(TimeStampedModel):
    name = models.CharField(max_length=255, unique=True)
    code = models.CharField(max_length=50, blank=True)
    faculty = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return self.name

class Researcher(TimeStampedModel):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True, null=True, blank=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='researchers')
    profile_url = models.URLField(blank=True)

    def __str__(self):
        return " ".join(filter(None, (self.first_name, self.last_name)))

class SDG(models.Model):
    id = models.PositiveIntegerField(primary_key=True)  # 1-17
    name = models.CharField(max_length=255)
    description = models.TextField()
    color_code = models.CharField(max_length=7)  # Hex code
    icon_url = models.URLField(blank=True)

    def __str__(self):
        return f"SDG {self.id}: {self.name}"

class ImpactEntity(TimeStampedModel):
    """Abstract base class for Projects, Publications, and Activities."""
    title = models.CharField(max_length=500)
    abstract = models.TextField(blank=True)
    date = models.DateField(null=True, blank=True) # Publication/Project start date
    year = models.PositiveIntegerField(null=True, blank=True, db_index=True) # Derived for efficient filtering
    url = models.URLField(blank=True)
    
    # Store complete raw metadata from scraper without loss
    raw_metadata = models.JSONField(default=dict, blank=True)
    
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='%(class)s_related')
    
    # Full text search support (Postgres only - commented out for SQLite)
    search_vector = SearchVectorField(null=True, blank=True)

    history = HistoricalRecords(inherit=True)

    class Meta:
        abstract = True
        indexes = [
            models.Index(fields=['year', 'department']),
            models.Index(fields=['title']),
            GinIndex(fields=['raw_metadata']), # For fast JSON classification
            GinIndex(fields=['search_vector']),
        ]

class Project(ImpactEntity):
    STATUS_CHOICES = [
        ('ongoing', 'Ongoing'), 
        ('completed', 'Completed')
    ]
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='ongoing')
    is_published = models.BooleanField(default=True, db_index=True)
    funding_source = models.CharField(max_length=255, blank=True)
    principal_investigator = models.ForeignKey(Researcher, on_delete=models.SET_NULL, null=True, related_name='projects_led')
    team_members = models.ManyToManyField(Researcher, related_name='projects_involved', blank=True)

    class Meta(ImpactEntity.Meta):
        permissions = [
            ("validate_project_classification", "Can validate SDG tags for projects"),
        ]

    def __str__(self):
        return f"Project: {self.title}"

class Publication(ImpactEntity):
    PUBLICATION_TYPES = [
        ('journal', 'Journal Article'),
        ('conference', 'Conference Paper'),
        ('book', 'Book'),
        ('thesis', 'Thesis'),
        ('other', 'Other'),
    ]
    type = models.CharField(max_length=50, choices=PUBLICATION_TYPES, default='journal')
    authors = models.ManyToManyField(Researcher, related_name='publications', blank=True)
    doi = models.CharField(max_length=100, blank=True, null=True, unique=True)
    journal_name = models.CharField(max_length=255, blank=True)
    source_identifier = models.CharField(max_length=255, blank=True, null=True, unique=True)
    is_published = models.BooleanField(default=True, db_index=True)

    def __str__(self):
        return f"Pub: {self.title}"

class Activity(ImpactEntity):
    """Community engagement, workshops, etc."""
    location = models.CharField(max_length=255, blank=True)
    participants_count = models.PositiveIntegerField(null=True, blank=True)
    organizers = models.ManyToManyField(Researcher, related_name='activities_organized')

    def __str__(self):
        return f"Activity: {self.title}"

class SDGClassification(TimeStampedModel):
    """Links an entity to an SDG with confidence and evidence."""
    METHOD_CHOICES = [
        ('AI', 'AI Classification'), 
        ('Keyword', 'Keyword Match'), 
        ('Manual', 'Manual Override')
    ]

    sdg = models.ForeignKey(SDG, on_delete=models.CASCADE)
    
    # Content Types to allow linking to any of the 3 impact models
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')

    confidence_score = models.FloatField(db_index=True) # 0.0 to 1.0
    method = models.CharField(max_length=50, choices=METHOD_CHOICES, default='AI')
    is_validated = models.BooleanField(default=False) # Reviewed by human
    
    justification = models.TextField(blank=True) # Explanation of why this match was made

    history = HistoricalRecords()

    class Meta:
        unique_together = ('sdg', 'content_type', 'object_id')
        indexes = [
            models.Index(fields=['confidence_score', 'is_validated']),
        ]

class Evidence(TimeStampedModel):
    """Specific evidence snippets supporting a classification."""
    classification = models.ForeignKey(SDGClassification, on_delete=models.CASCADE, related_name='evidence')
    text_snippet = models.TextField() # The exact text matched
    source_file = models.FileField(upload_to='evidence_docs/', null=True, blank=True)
    page_number = models.PositiveIntegerField(null=True, blank=True)
    relevance_score = models.FloatField(null=True)

class EntrySubmission(TimeStampedModel):
    class EntryType(models.TextChoices):
        PROJECT = "project", "Project"
        PUBLICATION = "publication", "Publication"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    submitted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    activity_type = models.CharField(max_length=11, choices=EntryType.choices)
    title = models.CharField(max_length=500)
    description = models.TextField()
    lead_author_username = models.CharField(max_length=150)
    lead_author_email = models.EmailField()
    user_agreed = models.BooleanField()
    status = models.CharField(max_length=8, choices=Status.choices, default=Status.PENDING)

    def __str__(self):
        return self.title
