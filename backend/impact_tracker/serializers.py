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
