from django.db import models
from applications.models import Application
from django.contrib.auth import get_user_model

User = get_user_model()

class Conversation(models.Model):
    application = models.OneToOneField(
        Application, 
        on_delete=models.CASCADE, 
        related_name='conversation'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Conversation: {self.application}"
    
    @property
    def student_name(self):
        return self.application.student.user.get_full_name() or self.application.student.user.username
    
    @property
    def company_name(self):
        return self.application.placement.company.company_name
    
    @property
    def placement_title(self):
        return self.application.placement.title
    
    @property
    def application_id(self):
        return self.application.id
    
    @property
    def last_message_at(self):
        last_msg = self.messages.last()
        return last_msg.timestamp if last_msg else self.created_at

class Message(models.Model):
    MESSAGE_TYPES = [
        ('standard', 'Standard Dispatch'),
        ('interview_notice', 'Interview Notice'),
        ('document', 'Document Attachment'),
        ('announcement', 'Official Memo'),
    ]

    conversation = models.ForeignKey(
        Conversation, 
        on_delete=models.CASCADE, 
        related_name='messages'
    )
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    message_type = models.CharField(max_length=30, choices=MESSAGE_TYPES, default='standard')
    attachment = models.FileField(upload_to='message_attachments/', null=True, blank=True)
    attachment_name = models.CharField(max_length=255, null=True, blank=True)
    attachment_size = models.IntegerField(null=True, blank=True)
    is_read = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['timestamp']
    
    def __str__(self):
        return f"Message from {self.sender.username} at {self.timestamp}"