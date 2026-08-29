import logging
from rest_framework import viewsets, permissions, status
from rest_framework.exceptions import PermissionDenied, NotFound
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import JSONParser, MultiPartParser, FormParser
from django.shortcuts import get_object_or_404
from django.db import transaction

from .models import Application, ApplicationTimeline
from .serializers import (
    ApplicationDetailSerializer, 
    ApplicationCreateSerializer,
    ApplicationTimelineSerializer
)
from messaging.models import Conversation
from accounts.emails import (
    send_application_submitted_notifications,
    send_application_status_update_notification,
    send_interview_invitation_notification,
)

logger = logging.getLogger(__name__)


class ApplicationViewSet(viewsets.ModelViewSet):
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ApplicationCreateSerializer
        return ApplicationDetailSerializer
    
    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Application.objects.none()
        
        base_qs = Application.objects.select_related(
            'student', 'student__user', 
            'placement', 'placement__company', 'placement__company__user'
        ).prefetch_related('timeline', 'timeline__created_by')
        
        if user.role == 'student':
            return base_qs.filter(student__user=user)
        elif user.role == 'company':
            return base_qs.filter(placement__company__user=user)
        elif user.role == 'coordinator':
            return base_qs.all()
        
        return Application.objects.none()
    
    def perform_create(self, serializer):
        if self.request.user.role != 'student':
            raise PermissionDenied("Only students can lodge applications.")
        
        student = self.request.user.student_profile
        placement = serializer.validated_data['placement']
        
        if placement.status != 'open':
            raise PermissionDenied("This placement is no longer accepting new applications.")
            
        if placement.available_slots <= 0:
            raise PermissionDenied("No slots are currently available for this placement.")
        
        application = serializer.save(student=student)
        
        # Create timeline entry
        ApplicationTimeline.objects.create(
            application=application,
            status_to='pending',
            notes='Application formally lodged in the register.',
            created_by=self.request.user
        )
        
        # Auto-create conversation thread
        Conversation.objects.get_or_create(application=application)

        # Trigger branded email notification to company and student
        try:
            send_application_submitted_notifications(application)
        except Exception as e:
            logger.error(f"Failed to dispatch application lodging notifications: {e}")
    
    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        application = self.get_object()
        new_status = request.data.get('status')
        notes = request.data.get('notes', '')
        company_remarks = request.data.get('company_remarks', '')
        interview_date = request.data.get('interview_date')
        interview_location = request.data.get('interview_location')
        
        if new_status not in dict(Application.STATUS_CHOICES):
            return Response(
                {'error': f'Invalid status. Allowed choices: {list(dict(Application.STATUS_CHOICES).keys())}'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check permissions
        allowed_roles = {
            'under_review': ['company', 'coordinator'],
            'shortlisted': ['company', 'coordinator'],
            'interview': ['company', 'coordinator'],
            'approved': ['company', 'coordinator'],
            'rejected': ['company', 'coordinator'],
            'withdrawn': ['student', 'coordinator'],
        }
        
        if new_status in allowed_roles:
            if request.user.role not in allowed_roles[new_status]:
                return Response(
                    {'error': 'You do not have administrative permission to modify this entry to this status.'},
                    status=status.HTTP_403_FORBIDDEN
                )
        
        old_status = application.status
        application.status = new_status
        if company_remarks:
            application.company_remarks = company_remarks
        elif notes:
            application.company_remarks = notes
        
        if interview_date:
            application.interview_date = interview_date
        if interview_location:
            application.interview_location = interview_location
        
        application.save()
        
        # Record timeline entry
        timeline_note = notes or f"Status transitioned from {old_status.replace('_', ' ')} to {new_status.replace('_', ' ')}."
        ApplicationTimeline.objects.create(
            application=application,
            status_from=old_status,
            status_to=new_status,
            notes=timeline_note,
            created_by=request.user
        )
        
        # If approved, initialize Tracking record and Conversation
        if new_status == 'approved':
            from tracking.models import Tracking
            Tracking.objects.get_or_create(
                application=application,
                student=application.student,
                defaults={
                    'start_date': None,
                    'status': 'not_started'
                }
            )
            Conversation.objects.get_or_create(application=application)
            
            # Check if slots are now filled
            placement = application.placement
            if placement.available_slots == 0:
                placement.status = 'filled'
                placement.save()

        # Send Branded Email Notifications
        try:
            if new_status == 'interview' and interview_date:
                send_interview_invitation_notification(
                    application=application,
                    interview_date_str=str(interview_date),
                    interview_location=interview_location or "To be communicated",
                    notes=notes
                )
            else:
                send_application_status_update_notification(
                    application=application,
                    old_status=old_status,
                    new_status=new_status,
                    notes=notes or company_remarks
                )
        except Exception as e:
            logger.error(f"Failed to dispatch status update email: {e}")
        
        serializer = ApplicationDetailSerializer(application)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def withdraw(self, request, pk=None):
        """Allow student to withdraw application."""
        application = self.get_object()
        if request.user.role == 'student' and application.student.user != request.user:
            return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)
        
        if application.status in ['approved', 'rejected', 'withdrawn']:
            return Response({'error': f'Cannot withdraw an application that is already {application.status}.'}, status=status.HTTP_400_BAD_REQUEST)
        
        old_status = application.status
        application.status = 'withdrawn'
        application.student_remarks = request.data.get('notes', 'Application withdrawn by candidate.')
        application.save()

        ApplicationTimeline.objects.create(
            application=application,
            status_from=old_status,
            status_to='withdrawn',
            notes=request.data.get('notes', 'Withdrawn by student.'),
            created_by=request.user
        )

        return Response({'message': 'Application withdrawn successfully.'}, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['post'])
    def add_note(self, request, pk=None):
        """Add an annotation or remark to the application timeline."""
        application = self.get_object()
        notes = request.data.get('notes', '').strip()
        if not notes:
            return Response({'error': 'Note text is required.'}, status=status.HTTP_400_BAD_REQUEST)
        
        timeline_entry = ApplicationTimeline.objects.create(
            application=application,
            status_from=application.status,
            status_to=application.status,
            notes=notes,
            created_by=request.user
        )
        
        return Response(ApplicationTimelineSerializer(timeline_entry).data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        user = request.user
        
        if user.role == 'student':
            applications = Application.objects.filter(student__user=user)
        elif user.role == 'company':
            applications = Application.objects.filter(placement__company__user=user)
        else:
            applications = Application.objects.all()
        
        stats = {
            'total': applications.count(),
            'pending': applications.filter(status='pending').count(),
            'under_review': applications.filter(status='under_review').count(),
            'shortlisted': applications.filter(status='shortlisted').count(),
            'interview': applications.filter(status='interview').count(),
            'approved': applications.filter(status='approved').count(),
            'rejected': applications.filter(status='rejected').count(),
            'withdrawn': applications.filter(status='withdrawn').count(),
        }
        
        return Response(stats)