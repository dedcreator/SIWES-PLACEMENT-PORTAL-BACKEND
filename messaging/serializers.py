from rest_framework import serializers
from .models import Conversation, Message

class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.get_full_name', read_only=True)
    sender_username = serializers.CharField(source='sender.username', read_only=True)
    sender_role = serializers.CharField(source='sender.role', read_only=True)
    attachment_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Message
        fields = [
            'id', 'conversation', 'sender', 'sender_name', 'sender_username', 
            'sender_role', 'content', 'message_type', 'attachment', 'attachment_url',
            'attachment_name', 'attachment_size', 'is_read', 'timestamp'
        ]
        read_only_fields = ['sender', 'timestamp', 'conversation', 'attachment_name', 'attachment_size']

    def get_attachment_url(self, obj):
        if obj.attachment:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.attachment.url)
            return obj.attachment.url
        return None

class ConversationSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(read_only=True)
    company_name = serializers.CharField(read_only=True)
    placement_title = serializers.CharField(read_only=True)
    last_message_at = serializers.DateTimeField(read_only=True)
    application_id = serializers.IntegerField(read_only=True)
    placement_id = serializers.SerializerMethodField()
    student_matric = serializers.SerializerMethodField()
    student_department = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    interview_date = serializers.SerializerMethodField()
    interview_location = serializers.SerializerMethodField()
    other_party_name = serializers.SerializerMethodField()
    other_party_role = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'application', 'application_id', 'placement_id', 'student_name', 
            'student_matric', 'student_department', 'company_name', 'placement_title', 
            'status', 'interview_date', 'interview_location', 'other_party_name',
            'other_party_role', 'last_message_at', 'created_at', 'last_message', 'unread_count'
        ]
    
    def get_placement_id(self, obj):
        return obj.application.placement_id if obj.application else None

    def get_student_matric(self, obj):
        try:
            return obj.application.student.matric_no
        except Exception:
            return ""

    def get_student_department(self, obj):
        try:
            return obj.application.student.department
        except Exception:
            return ""

    def get_status(self, obj):
        return obj.application.status if obj.application else "pending"

    def get_interview_date(self, obj):
        return obj.application.interview_date if obj.application else None

    def get_interview_location(self, obj):
        return obj.application.interview_location if obj.application else ""

    def get_other_party_name(self, obj):
        request = self.context.get('request')
        if request and request.user.role == 'company':
            return obj.student_name
        return obj.company_name

    def get_other_party_role(self, obj):
        request = self.context.get('request')
        if request and request.user.role == 'company':
            return 'Student Candidate'
        return 'Host Employer'

    def get_last_message(self, obj):
        last_msg = obj.messages.last()
        if last_msg:
            return {
                'id': last_msg.id,
                'content': last_msg.content[:140],
                'sender_name': last_msg.sender.get_full_name() or last_msg.sender.username,
                'sender_username': last_msg.sender.username,
                'message_type': last_msg.message_type,
                'has_attachment': bool(last_msg.attachment),
                'attachment_name': last_msg.attachment_name,
                'is_read': last_msg.is_read,
                'timestamp': last_msg.timestamp,
            }
        return None
    
    def get_unread_count(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.messages.filter(is_read=False).exclude(sender=request.user).count()
        return 0