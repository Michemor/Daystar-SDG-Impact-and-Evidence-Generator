from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from .models import Department, Researcher, Project, Publication, Activity, SDG, SDGClassification, Evidence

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

@admin.register(Project)
class ProjectAdmin(SimpleHistoryAdmin):
    list_display = ('title', 'department', 'status', 'year')
    list_filter = ('status', 'department', 'year')
    search_fields = ('title', 'abstract')
    autocomplete_fields = ['principal_investigator', 'team_members']

@admin.register(Publication)
class PublicationAdmin(SimpleHistoryAdmin):
    list_display = ('title', 'type', 'department', 'year')
    list_filter = ('type', 'year', 'department')
    search_fields = ('title', 'abstract')
    autocomplete_fields = ['authors']

@admin.register(Activity)
class ActivityAdmin(SimpleHistoryAdmin):
    list_display = ('title', 'location', 'participants_count', 'date')
    search_fields = ('title',)
