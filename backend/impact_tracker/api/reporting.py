from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.http import HttpResponse
from services.reporting import ReportService

class GenerateReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        dept_id = request.query_params.get('department_id')
        service = ReportService()
        pdf_content = service.generate_impact_report(dept_id)
        
        response = HttpResponse(pdf_content, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="impact_report.pdf"'
        return response
