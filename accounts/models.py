from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('company', 'Company'),
        ('coordinator', 'Coordinator'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=15, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Student(models.Model):
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='student_profile' 
    )
    matric_no = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100)
    level = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.matric_no}"

class Company(models.Model):
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='company_profile'  
    )
    company_name = models.CharField(max_length=200)
    industry = models.CharField(max_length=100)
    address = models.TextField()
    website = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.company_name


class NotificationPreference(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='notification_preferences'
    )
    email_application_updates = models.BooleanField(
        default=True,
        help_text="Receive email notifications when an application status changes."
    )
    email_new_messages = models.BooleanField(
        default=True,
        help_text="Receive email alerts when new direct correspondence is logged."
    )
    email_placement_digest = models.BooleanField(
        default=True,
        help_text="Receive periodic placement summaries and opportunity updates."
    )
    email_interview_alerts = models.BooleanField(
        default=True,
        help_text="Receive instant alerts for scheduled interviews and links."
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Notification Preferences for {self.user.username}"