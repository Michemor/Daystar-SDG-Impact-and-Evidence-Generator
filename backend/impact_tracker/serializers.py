from rest_framework import serializers
from .models import Department, Researcher, Project, Publication, Activity, SDG, SDGClassification, Evidence

class SDGSerializer(serializers.ModelSerializer):
    class Meta:
        model = SDG
        fields = '__all__'

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = '__all__'

class ResearcherSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)
    
    class Meta:
        model = Researcher
        fields = '__all__'

class EvidenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Evidence
        fields = '__all__'

class SDGClassificationSerializer(serializers.ModelSerializer):
    sdg_name = serializers.CharField(source='sdg.name', read_only=True)
    evidence = EvidenceSerializer(many=True, read_only=True)

    class Meta:
        model = SDGClassification
        fields = '__all__'

class ProjectSerializer(serializers.ModelSerializer):
    sdg_classifications = serializers.SerializerMethodField()
    
    class Meta:
        model = Project
        fields = '__all__'

    def get_sdg_classifications(self, obj):
        qs = SDGClassification.objects.filter(object_id=obj.id, content_type__model='project')
        return SDGClassificationSerializer(qs, many=True).data

class PublicationSerializer(serializers.ModelSerializer):
    sdg_classifications = serializers.SerializerMethodField()

    class Meta:
        model = Publication
        fields = '__all__'
    
    def get_sdg_classifications(self, obj):
        qs = SDGClassification.objects.filter(object_id=obj.id, content_type__model='publication')
        return SDGClassificationSerializer(qs, many=True).data

class PublicResearcherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Researcher
        fields = ("id", "first_name", "last_name", "department", "profile_url")


class PublicClassificationSerializer(serializers.ModelSerializer):
    sdg_name = serializers.CharField(source="sdg.name", read_only=True)
    evidence = serializers.SerializerMethodField()

    def get_evidence(self, obj):
        return obj.justification if obj.method in ("Keyword", "AI (Keyword)") else ""

    class Meta:
        model = SDGClassification
        fields = ("sdg", "sdg_name", "confidence_score", "is_validated", "evidence")


class PublicImpactSerializer(serializers.ModelSerializer):
    sdg_classifications = serializers.SerializerMethodField()
    department_name = serializers.CharField(source="department.name", read_only=True, default=None)

    def get_sdg_classifications(self, obj):
        classifications = SDGClassification.objects.filter(
            content_type__model=obj._meta.model_name, object_id=obj.pk,
        ).select_related("sdg")
        return PublicClassificationSerializer(classifications, many=True).data


class PublicProjectSerializer(PublicImpactSerializer):
    lead_author_name = serializers.CharField(source="principal_investigator", read_only=True, default=None)

    class Meta:
        model = Project
        fields = (
            "id", "title", "abstract", "date", "year", "url", "created_at",
            "status", "department_name", "lead_author_name", "sdg_classifications",
        )


class PublicPublicationSerializer(PublicImpactSerializer):
    lead_author_name = serializers.SerializerMethodField()

    def get_lead_author_name(self, obj):
        authors = ", ".join(str(author) for author in obj.authors.all())
        return authors or ", ".join(obj.raw_metadata.get("authors", []))

    class Meta:
        model = Publication
        fields = (
            "id", "title", "abstract", "date", "year", "url", "created_at",
            "type", "doi", "journal_name", "department_name", "lead_author_name", "sdg_classifications",
        )
