from django.contrib import admin
from django.db import transaction
from django.utils import timezone
from simple_history.admin import SimpleHistoryAdmin
from .models import Department, Researcher, Project, Publication, Activity, SDG, SDGClassification, Evidence, EntrySubmission

@admin.register(Department)
class DepartmentAdmin(SimpleHistoryAdmin):
    list_display = ('name', 'faculty', 'code')
    search_fields = ('name', 'code')

@admin.register(Researcher)
class ResearcherAdmin(SimpleHistoryAdmin):
    list_display = ('first_name', 'last_name', 'department', 'email')
    list_filter = ('department',)
    search_fields = ('first_name', 'last_name', 'email')

@admin.register(SDG)
class SDGAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'color_code')
    ordering = ('id',)

class EvidenceInline(admin.StackedInline):
    model = Evidence
    extra = 0

@admin.register(SDGClassification)
class SDGClassificationAdmin(SimpleHistoryAdmin):
    list_display = ('content_object', 'sdg', 'confidence_score', 'method', 'is_validated')
    list_filter = ('sdg', 'method', 'is_validated', 'content_type')
    inlines = [EvidenceInline]

class ImpactAdmin(SimpleHistoryAdmin):
    search_fields = ('title', 'abstract')
    actions = ('publish_selected',)

    @admin.action(permissions=['change'], description='Publish selected reviewed records')
    def publish_selected(self, request, queryset):
        count = 0
        with transaction.atomic():
            for record in queryset.select_for_update(of=("self",)).filter(is_published=False).order_by("pk"):
                record.is_published = True
                record.save(update_fields=['is_published', 'updated_at'])
                count += 1
        self.message_user(request, f"Published {count} records.")


@admin.register(Project)
class ProjectAdmin(ImpactAdmin):
    list_display = ('title', 'department', 'status', 'year', 'is_published')
    list_filter = ('is_published', 'status', 'department', 'year')
    autocomplete_fields = ['principal_investigator', 'team_members']


@admin.register(Publication)
class PublicationAdmin(ImpactAdmin):
    list_display = ('title', 'type', 'department', 'year', 'is_published')
    list_filter = ('is_published', 'type', 'year', 'department')
    autocomplete_fields = ['authors']
    readonly_fields = ('source_identifier',)

@admin.register(Activity)
class ActivityAdmin(SimpleHistoryAdmin):
    list_display = ('title', 'location', 'participants_count', 'date')
    search_fields = ('title',)

@admin.register(EntrySubmission)
class EntrySubmissionAdmin(admin.ModelAdmin):
    list_display = ("title", "activity_type", "submitted_by", "status", "created_at")
    list_filter = ("status", "activity_type")
    readonly_fields = (
        "submitted_by", "activity_type", "title", "description",
        "lead_author_username", "lead_author_email", "user_agreed", "status",
    )
    actions = ("approve", "reject")

    def has_add_permission(self, request):
        return False

    @admin.action(permissions=["change"], description="Approve and publish selected submissions")
    def approve(self, request, queryset):
        published = 0
        for entry in queryset.filter(status=EntrySubmission.Status.PENDING):
            model = Project if entry.activity_type == EntrySubmission.EntryType.PROJECT else Publication
            if not request.user.has_perm(f"impact_tracker.add_{model._meta.model_name}"):
                self.message_user(request, f"Permission required to publish {model._meta.verbose_name} entries.", level="warning")
                continue
            with transaction.atomic():
                claimed = EntrySubmission.objects.filter(
                    pk=entry.pk, status=EntrySubmission.Status.PENDING,
                ).update(status=EntrySubmission.Status.APPROVED, updated_at=timezone.now())
                if claimed:
                    model.objects.create(title=entry.title, abstract=entry.description)
                    published += 1
        self.message_user(request, f"Published {published} submissions.")

    @admin.action(permissions=["change"], description="Reject selected pending submissions")
    def reject(self, request, queryset):
        rejected = queryset.filter(status=EntrySubmission.Status.PENDING).update(
            status=EntrySubmission.Status.REJECTED, updated_at=timezone.now(),
        )
        self.message_user(request, f"Rejected {rejected} submissions.")
