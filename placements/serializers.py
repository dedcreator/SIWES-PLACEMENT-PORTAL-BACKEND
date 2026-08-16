from rest_framework import serializers
from .models import Placement

class PlacementSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source='company.company_name', read_only=True)
    company_industry = serializers.CharField(source='company.industry', read_only=True)
    company_address = serializers.CharField(source='company.address', read_only=True)
    company_website = serializers.CharField(source='company.website', read_only=True)
    company_email = serializers.CharField(source='company.user.email', read_only=True)
    available_slots = serializers.IntegerField(read_only=True)
    total_applications = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Placement
        fields = [
            'id', 'company', 'company_name', 'company_industry', 'company_address',
            'company_website', 'company_email', 'title', 'description', 'requirements',
            'location', 'state', 'slots', 'available_slots', 'total_applications',
            'duration_months', 'stipend', 'status', 'deadline', 'created_at', 'updated_at'
        ]
        read_only_fields = ['company', 'created_at', 'updated_at']