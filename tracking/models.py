from django.db import models
from accounts.models import Student
from applications.models import Application

class Tracking(models.Model):
    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('terminated', 'Terminated'),
    ]
    
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='tracking')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='tracking_records')
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_started')
    supervisor_name = models.CharField(max_length=200, blank=True)
    supervisor_email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Tracking - {self.student.user.get_full_name()}"

class ProgressReport(models.Model):
    tracking = models.ForeignKey(Tracking, on_delete=models.CASCADE, related_name='reports')
    week_number = models.PositiveIntegerField()
    report_text = models.TextField()
    challenges = models.TextField(blank=True)
    skills_learned = models.TextField(blank=True)
    supervisor_remarks = models.TextField(blank=True)
    is_reviewed = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['tracking', 'week_number']
        ordering = ['-week_number']
    
    def __str__(self):
        return f"Week {self.week_number} - {self.tracking.student.user.get_full_name()}"