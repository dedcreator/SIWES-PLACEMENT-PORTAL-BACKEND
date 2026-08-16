from rest_framework import serializers
from .models import Application, ApplicationTimeline

class ApplicationTimelineSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = ApplicationTimeline
        fields = ['id', 'status_from', 'status_to', 'notes', 'created_by_name', 'created_at']

class ApplicationDetailSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    student_email = serializers.CharField(source='student.user.email', read_only=True)
    student_phone = serializers.CharField(source='student.user.phone', read_only=True)
    student_matric = serializers.CharField(source='student.matric_no', read_only=True)
    student_department = serializers.CharField(source='student.department', read_only=True)
    student_level = serializers.CharField(source='student.level', read_only=True)
    
    company_name = serializers.CharField(source='placement.company.company_name', read_only=True)
    company_industry = serializers.CharField(source='placement.company.industry', read_only=True)
    company_address = serializers.CharField(source='placement.company.address', read_only=True)
    company_website = serializers.CharField(source='placement.company.website', read_only=True)
    company_email = serializers.CharField(source='placement.company.user.email', read_only=True)
    company_phone = serializers.CharField(source='placement.company.user.phone', read_only=True)
    
    placement_title = serializers.CharField(source='placement.title', read_only=True)
    placement_description = serializers.CharField(source='placement.description', read_only=True)
    placement_requirements = serializers.CharField(source='placement.requirements', read_only=True)
    placement_location = serializers.CharField(source='placement.location', read_only=True)
    placement_state = serializers.CharField(source='placement.state', read_only=True)
    placement_slots = serializers.IntegerField(source='placement.slots', read_only=True)
    placement_stipend = serializers.CharField(source='placement.stipend', read_only=True)
    placement_duration = serializers.IntegerField(source='placement.duration_months', read_only=True)
    
    timeline = ApplicationTimelineSerializer(many=True, read_only=True)
    
    class Meta:
        model = Application
        fields = [
            'id', 'student', 'student_name', 'student_email', 'student_phone',
            'student_matric', 'student_department', 'student_level',
            'placement', 'placement_title', 'placement_description',
            'placement_requirements', 'placement_location', 'placement_state',
            'placement_slots', 'placement_stipend', 'placement_duration',
            'company_name', 'company_industry', 'company_address',
            'company_website', 'company_email', 'company_phone',
            'status', 'cover_letter', 'resume', 'additional_documents',
            'date_applied', 'updated_at', 'company_remarks', 'student_remarks',
            'interview_date', 'interview_location', 'timeline'
        ]
        read_only_fields = ['student', 'date_applied', 'updated_at']

class ApplicationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ['placement', 'cover_letter', 'resume', 'additional_documents']
    
    def validate(self, data):
        student = self.context['request'].user.student_profile
        placement = data['placement']
        
        # Check if already applied
        if Application.objects.filter(student=student, placement=placement).exists():
            raise serializers.ValidationError("You have already applied for this placement")
        
        # Check if placement is open
        if placement.status != 'open':
            raise serializers.ValidationError("This placement is no longer accepting applications")
        
        # Check if slots available
        if placement.available_slots <= 0:
            raise serializers.ValidationError("No slots available for this placement")
        
        return data