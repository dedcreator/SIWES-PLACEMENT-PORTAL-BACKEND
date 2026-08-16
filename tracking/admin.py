from django.contrib import admin
from .models import Tracking, ProgressReport

class ProgressReportInline(admin.TabularInline):
    model = ProgressReport
    extra = 0
    readonly_fields = ['submitted_at']

@admin.register(Tracking)
class TrackingAdmin(admin.ModelAdmin):
    list_display = ['student', 'get_company', 'get_placement', 'status', 'start_date', 'end_date']
    list_filter = ['status', 'start_date']
    search_fields = ['student__user__username', 'student__user__email']
    inlines = [ProgressReportInline]
    
    def get_company(self, obj):
        return obj.application.placement.company.company_name
    get_company.short_description = 'Company'
    
    def get_placement(self, obj):
        return obj.application.placement.title
    get_placement.short_description = 'Placement'

@admin.register(ProgressReport)
class ProgressReportAdmin(admin.ModelAdmin):
    list_display = ['tracking', 'week_number', 'submitted_at']
    list_filter = ['submitted_at', 'week_number']