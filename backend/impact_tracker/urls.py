from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    DepartmentViewSet, ResearcherViewSet, 
    ProjectViewSet, PublicationViewSet, 
    SDGViewSet, SDGClassificationViewSet
)
from .api.analytics import OverallImpactView, SDGDistributionView, DepartmentImpactView
from .api.reporting import GenerateReportView

router = DefaultRouter()
router.register(r'departments', DepartmentViewSet)
router.register(r'researchers', ResearcherViewSet)
router.register(r'projects', ProjectViewSet)
router.register(r'publications', PublicationViewSet)
router.register(r'sdgs', SDGViewSet)
router.register(r'classifications', SDGClassificationViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('analytics/overall/', OverallImpactView.as_view(), name='analytics-overall'),
    path('analytics/sdg-distribution/', SDGDistributionView.as_view(), name='analytics-sdg'),
    path('analytics/department-impact/', DepartmentImpactView.as_view(), name='analytics-dept'),
    path('reports/generate/', GenerateReportView.as_view(), name='generate-report'),
]
