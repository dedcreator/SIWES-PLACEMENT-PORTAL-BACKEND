from django.contrib import admin
from .models import Application

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['student', 'placement', 'company_name', 'status', 'date_applied']
    list_filter = ['status', 'date_applied']
    search_fields = ['student__user__username', 'student__matric_no', 
                    'placement__title', 'placement__company__company_name']
    
    def company_name(self, obj):
        return obj.placement.company.company_name
    company_name.short_description = 'Company'