import logging
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .models import Conversation, Message
from .serializers import ConversationSerializer, MessageSerializer
from accounts.emails import send_new_message_notification

logger = logging.getLogger(__name__)

class ConversationListView(generics.ListAPIView):
    serializer_class = ConversationSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Conversation.objects.none()
        
        base_qs = Conversation.objects.select_related(
            'application', 
            'application__student', 
            'application__student__user',
            'application__placement',
            'application__placement__company'
        ).prefetch_related('messages')

        if user.role == 'student':
            return base_qs.filter(application__student__user=user)
        elif user.role == 'company':
            return base_qs.filter(application__placement__company__user=user)
        elif user.role == 'coordinator':
            return base_qs.all()
        
        return Conversation.objects.none()


class MessageListView(generics.ListCreateAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None
    
    def get_queryset(self):
        application_id = self.kwargs.get('application_id')
        user = self.request.user
        try:
            conversation = Conversation.objects.get(application_id=application_id)
            
            # Security: check that the user is allowed to access this conversation
            app = conversation.application
            if user.role == 'student' and app.student.user != user:
                return Message.objects.none()
            elif user.role == 'company' and app.placement.company.user != user:
                return Message.objects.none()

            # Automatically mark unread messages from other parties as read
            conversation.messages.filter(is_read=False).exclude(sender=user).update(is_read=True)

            return Message.objects.filter(conversation=conversation).select_related('sender')
        except Conversation.DoesNotExist:
            return Message.objects.none()
    
    def perform_create(self, serializer):
        application_id = self.kwargs.get('application_id')
        
        from applications.models import Application
        try:
            application = Application.objects.get(id=application_id)
        except Application.DoesNotExist:
            from rest_framework.exceptions import NotFound
            raise NotFound("Application record not found")
        
        # Verify permissions
        user = self.request.user
        if user.role == 'student' and application.student.user != user:
            raise permissions.PermissionDenied("You are not authorized to message in this thread.")
        elif user.role == 'company' and application.placement.company.user != user:
            raise permissions.PermissionDenied("You are not authorized to message in this thread.")
        
        conversation, created = Conversation.objects.get_or_create(application=application)
        message = serializer.save(conversation=conversation, sender=user)

        # Determine recipient
        recipient_user = None
        if user.role == 'student':
            recipient_user = application.placement.company.user
        elif user.role == 'company':
            recipient_user = application.student.user
        elif user.role == 'coordinator':
            # Coordinator messages student by default or company
            recipient_user = application.student.user

        if recipient_user:
            try:
                send_new_message_notification(message, recipient_user)
            except Exception as e:
                logger.error(f"Failed to dispatch new message notification: {e}")
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)