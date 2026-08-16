from django.db import models
from accounts.models import Student
from placements.models import Placement

class Application(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('under_review', 'Under Review'),
        ('shortlisted', 'Shortlisted'),
        ('interview', 'Interview Scheduled'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('withdrawn', 'Withdrawn'),
    ]
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='applications')
    placement = models.ForeignKey(Placement, on_delete=models.CASCADE, related_name='applications')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    cover_letter = models.TextField(blank=True)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    additional_documents = models.FileField(upload_to='documents/', blank=True, null=True)
    date_applied = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    company_remarks = models.TextField(blank=True)
    student_remarks = models.TextField(blank=True)
    interview_date = models.DateTimeField(null=True, blank=True)
    interview_location = models.CharField(max_length=200, blank=True)
    
    class Meta:
        unique_together = ['student', 'placement']
        ordering = ['-date_applied']
    
    def __str__(self):
        return f"{self.student.user.get_full_name()} - {self.placement.title}"

class ApplicationTimeline(models.Model):
    """Track status changes and notes"""
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='timeline')
    status_from = models.CharField(max_length=20, blank=True)
    status_to = models.CharField(max_length=20)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.application} - {self.status_to} at {self.created_at}"