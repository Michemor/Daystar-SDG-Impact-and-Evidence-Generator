from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.db.models import Count, Q
from impact_tracker.models import Project, Publication, Activity, SDGClassification, Department, SDG

from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page

class OverallImpactView(APIView):
    """
    Returns high-level statistics for the dashboard.
    """
    permission_classes = [AllowAny]

    @method_decorator(cache_page(60*15)) # Cache for 15 minutes
    def get(self, request):
        total_projects = Project.objects.count()
        total_publications = Publication.objects.count()
        total_activities = Activity.objects.count()
        
        # Unique departments contributing
        active_depts = Department.objects.filter(
            Q(project_related__isnull=False) | 
            Q(publication_related__isnull=False)
        ).distinct().count()

        return Response({
            "total_projects": total_projects,
            "total_publications": total_publications,
            "total_activities": total_activities,
            "active_departments": active_depts
        })

class SDGDistributionView(APIView):
    """
    Returns the count of entities mapped to each SDG.
    """
    permission_classes = [AllowAny]

    @method_decorator(cache_page(60*15))
    def get(self, request):
        # Aggregate classifications by SDG
        data = SDGClassification.objects.values('sdg__id', 'sdg__name', 'sdg__color_code') \
            .annotate(count=Count('id')) \
            .order_by('sdg__id')
            
        formatted_data = [
            {
                "sdg_id": item['sdg__id'],
                "name": item['sdg__name'],
                "color": item['sdg__color_code'],
                "count": item['count']
            }
            for item in data
        ]
        
        return Response(formatted_data)

class DepartmentImpactView(APIView):
    """
    Returns impact metrics broken down by department.
    """
    permission_classes = [AllowAny]

    @method_decorator(cache_page(60*15))
    def get(self, request):
        depts = Department.objects.annotate(
            project_count=Count('project_related', distinct=True),
            publication_count=Count('publication_related', distinct=True)
        ).values('name', 'project_count', 'publication_count')
        
        return Response(list(depts))
