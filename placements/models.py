from django.db import models
from accounts.models import Company

class Placement(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('closed', 'Closed'),
        ('filled', 'Filled'),
    ]
    
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='placements')
    title = models.CharField(max_length=200)
    description = models.TextField()
    requirements = models.TextField(blank=True)
    location = models.CharField(max_length=200)
    state = models.CharField(max_length=100)
    slots = models.PositiveIntegerField()
    duration_months = models.PositiveIntegerField(default=6)
    stipend = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    deadline = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} at {self.company.company_name}"
    
    @property
    def available_slots(self):
        approved_count = self.applications.filter(status='approved').count()
        return max(0, self.slots - approved_count)
    
    @property
    def total_applications(self):
        return self.applications.count()