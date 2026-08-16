from rest_framework import serializers
from .models import Tracking, ProgressReport

class ProgressReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProgressReport
        fields = [
            'id', 'tracking', 'week_number', 'report_text', 
            'challenges', 'skills_learned', 'supervisor_remarks',
            'is_reviewed', 'submitted_at'
        ]
        read_only_fields = ['tracking', 'submitted_at']

class TrackingSerializer(serializers.ModelSerializer):
    reports = ProgressReportSerializer(many=True, read_only=True)
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    student_matric = serializers.CharField(source='student.matric_no', read_only=True)
    student_department = serializers.CharField(source='student.department', read_only=True)
    student_email = serializers.CharField(source='student.user.email', read_only=True)
    company_name = serializers.CharField(source='application.placement.company.company_name', read_only=True)
    placement_title = serializers.CharField(source='application.placement.title', read_only=True)
    
    class Meta:
        model = Tracking
        fields = [
            'id', 'application', 'student', 'student_name', 'student_matric',
            'student_department', 'student_email', 'company_name', 'placement_title',
            'start_date', 'end_date', 'status', 'supervisor_name',
            'supervisor_email', 'reports', 'created_at', 'updated_at'
        ]
        read_only_fields = ['student', 'created_at', 'updated_at']
    
    def validate(self, data):
        if data.get('start_date') and data.get('end_date'):
            if data['end_date'] < data['start_date']:
                raise serializers.ValidationError({
                    "end_date": "End date must be after start date"
                })
        return data