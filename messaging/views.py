import logging
from django.db.models import Q, Max
from rest_framework import generics, permissions, status, parsers
from rest_framework.exceptions import PermissionDenied, NotFound
from rest_framework.views import APIView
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
            'application__placement__company',
            'application__placement__company__user'
        ).prefetch_related('messages', 'messages__sender')

        if user.role == 'student':
            qs = base_qs.filter(application__student__user=user)
        elif user.role == 'company':
            qs = base_qs.filter(application__placement__company__user=user)
        elif user.role == 'coordinator':
            qs = base_qs.all()
        else:
            return Conversation.objects.none()

        # Handle Search filter if provided
        search_query = self.request.query_params.get('search', '').strip()
        if search_query:
            qs = qs.filter(
                Q(application__placement__title__icontains=search_query) |
                Q(application__student__user__first_name__icontains=search_query) |
                Q(application__student__user__last_name__icontains=search_query) |
                Q(application__student__user__username__icontains=search_query) |
                Q(application__student__matric_no__icontains=search_query) |
                Q(application__placement__company__company_name__icontains=search_query) |
                Q(messages__content__icontains=search_query)
            ).distinct()

        # Sort conversations by last message timestamp (or creation timestamp)
        qs = qs.annotate(
            latest_msg_time=Max('messages__timestamp')
        ).order_by('-latest_msg_time', '-created_at')

        return qs


class MessageListView(generics.ListCreateAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [parsers.MultiPartParser, parsers.FormParser, parsers.JSONParser]
    pagination_class = None

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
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
            raise PermissionDenied("You are not authorized to message in this thread.")
        elif user.role == 'company' and application.placement.company.user != user:
            raise PermissionDenied("You are not authorized to message in this thread.")
        
        conversation, created = Conversation.objects.get_or_create(application=application)

        # Handle attachment metadata if present
        extra_kwargs = {}
        attachment_file = self.request.FILES.get('attachment')
        if attachment_file:
            extra_kwargs['attachment_name'] = attachment_file.name
            extra_kwargs['attachment_size'] = attachment_file.size
            if not self.request.data.get('message_type') or self.request.data.get('message_type') == 'standard':
                extra_kwargs['message_type'] = 'document'

        message = serializer.save(conversation=conversation, sender=user, **extra_kwargs)

        # Determine recipient
        recipient_user = None
        if user.role == 'student':
            recipient_user = application.placement.company.user
        elif user.role == 'company':
            recipient_user = application.student.user
        elif user.role == 'coordinator':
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


class UnreadCountView(APIView):
    """
    Returns the total number of unread messages across all conversations for the authenticated user.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.role == 'student':
            unread_count = Message.objects.filter(
                conversation__application__student__user=user,
                is_read=False
            ).exclude(sender=user).count()
        elif user.role == 'company':
            unread_count = Message.objects.filter(
                conversation__application__placement__company__user=user,
                is_read=False
            ).exclude(sender=user).count()
        elif user.role == 'coordinator':
            unread_count = Message.objects.filter(
                is_read=False
            ).exclude(sender=user).count()
        else:
            unread_count = 0

        return Response({
            'unread_count': unread_count
        })


class MarkConversationReadView(APIView):
    """
    Marks all unread messages in a given conversation thread as read.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, application_id):
        user = request.user
        try:
            conversation = Conversation.objects.get(application_id=application_id)
            updated_count = conversation.messages.filter(
                is_read=False
            ).exclude(sender=user).update(is_read=True)
            return Response({
                'marked_read': True,
                'updated_count': updated_count
            })
        except Conversation.DoesNotExist:
            return Response({'error': 'Conversation not found'}, status=status.HTTP_404_NOT_FOUND)