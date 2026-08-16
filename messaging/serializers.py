from rest_framework import serializers
from .models import Conversation, Message

class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.get_full_name', read_only=True)
    sender_username = serializers.CharField(source='sender.username', read_only=True)
    
    class Meta:
        model = Message
        fields = [
            'id', 'conversation', 'sender', 'sender_name', 'sender_username', 
            'content', 'is_read', 'timestamp'
        ]
        read_only_fields = ['sender', 'timestamp', 'conversation']

class ConversationSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(read_only=True)
    company_name = serializers.CharField(read_only=True)
    placement_title = serializers.CharField(read_only=True)
    last_message_at = serializers.DateTimeField(read_only=True)
    application_id = serializers.IntegerField(read_only=True)
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'application', 'application_id', 'student_name', 
            'company_name', 'placement_title', 'last_message_at', 
            'created_at', 'last_message', 'unread_count'
        ]
    
    def get_last_message(self, obj):
        last_msg = obj.messages.last()
        if last_msg:
            return {
                'content': last_msg.content[:100],
                'sender_name': last_msg.sender.get_full_name() or last_msg.sender.username,
                'timestamp': last_msg.timestamp,
            }
        return None
    
    def get_unread_count(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.messages.filter(is_read=False).exclude(sender=request.user).count()
        return 0