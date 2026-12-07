from rest_framework import viewsets, status, permissions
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
)


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class ResearcherViewSet(viewsets.ModelViewSet):
    queryset = Researcher.objects.all()
    serializer_class = ResearcherSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["department", "email"]


class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["department", "status", "year"]


class PublicationViewSet(viewsets.ModelViewSet):
    queryset = Publication.objects.all()
    serializer_class = PublicationSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["department", "type", "year"]


class SDGViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SDG.objects.all()
    serializer_class = SDGSerializer


class SDGClassificationViewSet(viewsets.ModelViewSet):
    queryset = SDGClassification.objects.all()
    serializer_class = SDGClassificationSerializer
    permission_classes = [
        permissions.IsAuthenticated
    ]  # Only logged in users can validate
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
