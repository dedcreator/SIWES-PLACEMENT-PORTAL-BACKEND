import logging
from rest_framework import viewsets, permissions, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Tracking, ProgressReport
from .serializers import TrackingSerializer, ProgressReportSerializer
from accounts.emails import send_progress_report_notification

logger = logging.getLogger(__name__)

class TrackingViewSet(viewsets.ModelViewSet):
    serializer_class = TrackingSerializer
    
    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Tracking.objects.none()
        
        base_qs = Tracking.objects.select_related(
            'student', 'student__user',
            'application', 'application__placement', 'application__placement__company'
        ).prefetch_related('reports')
        
        if user.role == 'student':
            return base_qs.filter(student__user=user)
        elif user.role == 'company':
            return base_qs.filter(application__placement__company__user=user)
        elif user.role == 'coordinator':
            return base_qs.all()
        
        return Tracking.objects.none()
    
    def get_permissions(self):
        return [permissions.IsAuthenticated()]

    def perform_update(self, serializer):
        user = self.request.user
        tracking = self.get_object()
        # Student cannot change supervisor or tracking status directly
        if user.role == 'student' and (
            'status' in serializer.validated_data or 
            'supervisor_name' in serializer.validated_data or
            'supervisor_email' in serializer.validated_data
        ):
            raise PermissionDenied("Students cannot modify supervisor details or placement tracking status.")
        serializer.save()
    
    @action(detail=True, methods=['post'])
    def submit_report(self, request, pk=None):
        tracking = self.get_object()
        
        if request.user != tracking.student.user:
            return Response(
                {'error': 'Not authorized to log reports for this placement.'}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        # If tracking status is not in_progress, update it to in_progress if start_date exists or first report
        if tracking.status == 'not_started':
            tracking.status = 'in_progress'
            tracking.save()
        
        serializer = ProgressReportSerializer(data=request.data)
        if serializer.is_valid():
            report = serializer.save(tracking=tracking)
            
            # Send email dispatch
            try:
                send_progress_report_notification(report)
            except Exception as e:
                logger.error(f"Failed to dispatch progress report notification: {e}")
                
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def review_report(self, request, pk=None):
        """Allows company supervisor or coordinator to review a progress report"""
        tracking = self.get_object()
        user = request.user
        
        if user.role not in ['company', 'coordinator']:
            return Response({'error': 'Only supervisors and coordinators can review reports.'}, status=status.HTTP_403_FORBIDDEN)
        
        report_id = request.data.get('report_id')
        remarks = request.data.get('supervisor_remarks', '')
        
        try:
            report = tracking.reports.get(id=report_id)
            report.supervisor_remarks = remarks
            report.is_reviewed = True
            report.save()
            return Response(ProgressReportSerializer(report).data, status=status.HTTP_200_OK)
        except ProgressReport.DoesNotExist:
            return Response({'error': 'Report not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['get'])
    def reports(self, request, pk=None):
        """Get all progress reports for a tracking record"""
        tracking = self.get_object()
        reports = tracking.reports.all().order_by('-week_number')
        serializer = ProgressReportSerializer(reports, many=True)
        return Response(serializer.data)