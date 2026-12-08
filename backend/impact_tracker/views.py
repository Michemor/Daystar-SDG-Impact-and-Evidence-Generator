from rest_framework import viewsets, status, permissions
from rest_framework.exceptions import ValidationError
from rest_framework.filters import SearchFilter
from rest_framework.pagination import PageNumberPagination
from django.contrib.contenttypes.models import ContentType
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import (
    Department,
    Researcher,
    Project,
    Publication,
    Activity,
    SDG,
    SDGClassification,
)
from .serializers import (
    DepartmentSerializer,
    ResearcherSerializer,
    ProjectSerializer,
    PublicationSerializer,
    SDGClassificationSerializer,
    SDGSerializer,
    PublicProjectSerializer,
    PublicPublicationSerializer,
    PublicResearcherSerializer,
    CatalogProjectSerializer,
    CatalogPublicationSerializer,
)


class StaffWrites(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS or request.user.is_staff


class PublishedViewSet(viewsets.ModelViewSet):
    permission_classes = [StaffWrites]

    def get_serializer_class(self):
        if not self.request.user.is_staff:
            return self.public_serializer_class
        return self.serializer_class


class ImpactPagination(PageNumberPagination):
    def get_page_size(self, request):
        if not request.user.is_staff:
            view = request.query_params.get("view")
            if view == "recent":
                return 5
            if view == "catalogue":
                return 20
        return super().get_page_size(request)


class ImpactViewSet(PublishedViewSet):
    pagination_class = ImpactPagination

    def get_serializer_class(self):
        if (self.action == "list" and not self.request.user.is_staff
                and self.request.query_params.get("view") in ("catalogue", "recent")):
            return self.catalog_serializer_class
        return super().get_serializer_class()

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.method in permissions.SAFE_METHODS:
            queryset = queryset.filter(is_published=True)
        return filter_impact_goal(queryset, self.request.query_params.get("sdg"))


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [StaffWrites]


class ResearcherViewSet(PublishedViewSet):
    queryset = Researcher.objects.order_by("pk")
    serializer_class = ResearcherSerializer
    public_serializer_class = PublicResearcherSerializer
    filter_backends = [DjangoFilterBackend]
    @property
    def filterset_fields(self):
        return ["department", "email"] if self.request.user.is_staff else ["department"]


class ProjectViewSet(ImpactViewSet):
    queryset = Project.objects.select_related("department", "principal_investigator").order_by("-created_at", "-pk")
    serializer_class = ProjectSerializer
    public_serializer_class = PublicProjectSerializer
    catalog_serializer_class = CatalogProjectSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ["title", "abstract", "principal_investigator__first_name", "principal_investigator__last_name"]
    filterset_fields = ["department", "status", "year"]

class PublicationViewSet(ImpactViewSet):
    queryset = Publication.objects.select_related("department").prefetch_related("authors").order_by("-created_at", "-pk")
    serializer_class = PublicationSerializer
    public_serializer_class = PublicPublicationSerializer
    catalog_serializer_class = CatalogPublicationSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ["title", "abstract", "doi", "journal_name", "raw_metadata__authors"]
    filterset_fields = ["department", "type", "year"]

def filter_impact_goal(queryset, goal):
    if goal is None:
        return queryset
    if goal not in {str(sdg) for sdg in range(1, 18)}:
        raise ValidationError({"sdg": "Enter an SDG number from 1 to 17."})
    entity_type = ContentType.objects.get_for_model(queryset.model)
    tags = SDGClassification.objects.filter(content_type=entity_type, sdg_id=goal)
    return queryset.filter(pk__in=tags.values("object_id"))


class SDGViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SDG.objects.order_by("pk")
    serializer_class = SDGSerializer


class SDGClassificationViewSet(viewsets.ModelViewSet):
    queryset = SDGClassification.objects.all()
    serializer_class = SDGClassificationSerializer
    permission_classes = [permissions.IsAdminUser]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["sdg", "is_validated", "method"]

    @action(detail=True, methods=["post"])
    def validate(self, request, pk=None):
        classification = self.get_object()
        classification.is_validated = True
        classification.save()
        return Response({"status": "validated"})

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        classification = self.get_object()
        classification.delete()
        return Response({"status": "rejected"})
