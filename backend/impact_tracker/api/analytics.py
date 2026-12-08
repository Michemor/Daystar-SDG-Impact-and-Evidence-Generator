from django.contrib.contenttypes.models import ContentType
from django.db.models import Count, Q
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from impact_tracker.models import Activity, Department, Project, Publication, Researcher, SDG, SDGClassification


def published_tags():
    types = ContentType.objects.get_for_models(Project, Publication, Activity)
    return SDGClassification.objects.filter(
        Q(content_type=types[Project], object_id__in=Project.objects.filter(is_published=True).values("pk"))
        | Q(content_type=types[Publication], object_id__in=Publication.objects.filter(is_published=True).values("pk"))
        | Q(content_type=types[Activity], object_id__in=Activity.objects.values("pk"))
    )


class OverallImpactView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        publications = Publication.objects.filter(is_published=True)
        projects = Project.objects.filter(is_published=True)
        active_departments = Department.objects.filter(
            Q(project_related__is_published=True) | Q(publication_related__is_published=True)
        ).distinct().count()
        growth = list(projects.filter(year__isnull=False).values("year")
                      .annotate(projects=Count("pk")).order_by("year"))
        tagged = published_tags()
        types = ContentType.objects.get_for_models(Project, Publication)
        total_publications = publications.count()
        publication_tags = tagged.filter(content_type=types[Publication]).aggregate(
            tagged=Count("object_id", distinct=True),
            reviewed=Count("object_id", distinct=True, filter=Q(is_validated=True)),
        )
        by_goal = {
            item["sdg_id"]: item
            for item in tagged.values("sdg_id").annotate(
                project_count=Count("id", filter=Q(content_type=types[Project])),
                publication_count=Count("id", filter=Q(content_type=types[Publication])),
            )
        }
        return Response({
            "total_projects": projects.count(),
            "total_publications": total_publications,
            "publication_classification": {
                "reviewed": publication_tags["reviewed"],
                "suggested_only": publication_tags["tagged"] - publication_tags["reviewed"],
                "untagged": total_publications - publication_tags["tagged"],
            },
            "total_activities": Activity.objects.count(),
            "total_researchers": Researcher.objects.count(),
            "active_departments": active_departments,
            "active_sdgs": tagged.values("sdg_id").distinct().count(),
            "project_growth": growth,
            "sdgs": [
                {
                    "id": goal.pk,
                    "title": goal.name,
                    "description": goal.description,
                    "color": goal.color_code,
                    "project_count": by_goal.get(goal.pk, {}).get("project_count", 0),
                    "publication_count": by_goal.get(goal.pk, {}).get("publication_count", 0),
                }
                for goal in SDG.objects.order_by("pk")
            ],
        })


class SDGDistributionView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        rows = published_tags().values("sdg_id", "sdg__name", "sdg__color_code").annotate(count=Count("id"))
        return Response([
            {"sdg_id": row["sdg_id"], "name": row["sdg__name"], "color": row["sdg__color_code"], "count": row["count"]}
            for row in rows.order_by("sdg_id")
        ])


class DepartmentImpactView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        rows = Department.objects.annotate(
            project_count=Count("project_related", distinct=True, filter=Q(project_related__is_published=True)),
            publication_count=Count("publication_related", distinct=True, filter=Q(publication_related__is_published=True)),
        ).values("name", "project_count", "publication_count")
        return Response(list(rows))
