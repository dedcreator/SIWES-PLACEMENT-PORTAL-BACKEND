from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from .models import Student, Company, NotificationPreference
from django_rest_passwordreset.serializers import PasswordTokenSerializer

User = get_user_model()


class StudentProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = ['id', 'matric_no', 'department', 'level']


class CompanyProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ['id', 'company_name', 'industry', 'address', 'website']


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationPreference
        fields = [
            'id', 'email_application_updates', 'email_new_messages',
            'email_placement_digest', 'email_interview_alerts', 'updated_at'
        ]
        read_only_fields = ['id', 'updated_at']


class UserSerializer(serializers.ModelSerializer):
    student_profile = StudentProfileSerializer(read_only=True)
    company_profile = CompanyProfileSerializer(read_only=True)
    notification_preferences = NotificationPreferenceSerializer(read_only=True)

    # Optional write fields for profile updates
    matric_no = serializers.CharField(write_only=True, required=False, allow_blank=True)
    department = serializers.CharField(write_only=True, required=False, allow_blank=True)
    level = serializers.CharField(write_only=True, required=False, allow_blank=True)
    company_name = serializers.CharField(write_only=True, required=False, allow_blank=True)
    industry = serializers.CharField(write_only=True, required=False, allow_blank=True)
    address = serializers.CharField(write_only=True, required=False, allow_blank=True)
    website = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'role', 'phone',
            'student_profile', 'company_profile', 'notification_preferences',
            'matric_no', 'department', 'level',
            'company_name', 'industry', 'address', 'website'
        ]
        read_only_fields = ['id', 'username', 'role']

    def update(self, instance, validated_data):
        matric_no = validated_data.pop('matric_no', None)
        department = validated_data.pop('department', None)
        level = validated_data.pop('level', None)
        company_name = validated_data.pop('company_name', None)
        industry = validated_data.pop('industry', None)
        address = validated_data.pop('address', None)
        website = validated_data.pop('website', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if instance.role == 'student':
            student, _ = Student.objects.get_or_create(user=instance)
            if matric_no is not None:
                student.matric_no = matric_no
            if department is not None:
                student.department = department
            if level is not None:
                student.level = level
            student.save()
        elif instance.role == 'company':
            company, _ = Company.objects.get_or_create(user=instance)
            if company_name is not None:
                company.company_name = company_name
            if industry is not None:
                company.industry = industry
            if address is not None:
                company.address = address
            if website is not None:
                company.website = website
            company.save()

        return instance


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=False, allow_blank=True)
    password_confirm = serializers.CharField(write_only=True, required=False, allow_blank=True)
    role = serializers.ChoiceField(choices=User.ROLE_CHOICES)
    
    # Student-specific fields
    matric_no = serializers.CharField(required=False, allow_blank=True)
    department = serializers.CharField(required=False, allow_blank=True)
    level = serializers.CharField(required=False, allow_blank=True)
    
    # Company-specific fields
    company_name = serializers.CharField(required=False, allow_blank=True)
    industry = serializers.CharField(required=False, allow_blank=True)
    address = serializers.CharField(required=False, allow_blank=True)
    website = serializers.URLField(required=False, allow_blank=True)

    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'password2', 'password_confirm',
            'first_name', 'last_name', 'role', 'phone',
            'matric_no', 'department', 'level',
            'company_name', 'industry', 'address', 'website'
        ]

    def validate(self, attrs):
        confirm_pass = attrs.pop('password2', None) or attrs.pop('password_confirm', None)
        if confirm_pass and attrs['password'] != confirm_pass:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        
        # Validate role-specific fields
        role = attrs.get('role')
        
        if role == 'student':
            if not attrs.get('matric_no'):
                raise serializers.ValidationError({"matric_no": "Matric number is required for students"})
            if not attrs.get('department'):
                raise serializers.ValidationError({"department": "Department is required for students"})
            if not attrs.get('level'):
                raise serializers.ValidationError({"level": "Level is required for students"})
        
        elif role == 'company':
            if not attrs.get('company_name'):
                raise serializers.ValidationError({"company_name": "Company name is required"})
            if not attrs.get('industry'):
                raise serializers.ValidationError({"industry": "Industry is required"})
            if not attrs.get('address'):
                raise serializers.ValidationError({"address": "Address is required"})
        
        return attrs

    def create(self, validated_data):
        role = validated_data.pop('role')
        matric_no = validated_data.pop('matric_no', None)
        department = validated_data.pop('department', None)
        level = validated_data.pop('level', None)
        company_name = validated_data.pop('company_name', None)
        industry = validated_data.pop('industry', None)
        address = validated_data.pop('address', None)
        website = validated_data.pop('website', None)
        
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            role=role,
            phone=validated_data.get('phone', '')
        )
        
        # Create default notification preference
        NotificationPreference.objects.get_or_create(user=user)

        if role == 'student':
            Student.objects.create(
                user=user,
                matric_no=matric_no,
                department=department,
                level=level
            )
        elif role == 'company':
            Company.objects.create(
                user=user,
                company_name=company_name,
                industry=industry,
                address=address,
                website=website or ''
            )
        
        return user


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(required=True, write_only=True, validators=[validate_password])
    confirm_password = serializers.CharField(required=True, write_only=True)

    def validate(self, data):
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError({"confirm_password": "New passwords do not match."})
        return data


class CustomPasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()


class CustomPasswordTokenSerializer(PasswordTokenSerializer):
    password = serializers.CharField(write_only=True)
    token = serializers.CharField()