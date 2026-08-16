import logging
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import authenticate, get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from django_rest_passwordreset.views import ResetPasswordConfirm, ResetPasswordRequestToken
from django_rest_passwordreset.models import ResetPasswordToken
from django.conf import settings

from .models import NotificationPreference
from .serializers import (
    UserSerializer,
    RegisterSerializer,
    ChangePasswordSerializer,
    NotificationPreferenceSerializer,
)
from .emails import (
    send_welcome_email,
    send_password_reset_dispatch,
)

logger = logging.getLogger(__name__)
User = get_user_model()


class RegisterView(generics.CreateAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Dispatched branded welcome email (fail-safe)
        try:
            send_welcome_email(user)
        except Exception as e:
            logger.error(f"Failed to dispatch welcome email to {user.email}: {e}")
        
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        username = request.data.get('username', '').strip()
        password = request.data.get('password', '')
        
        if not username:
            return Response(
                {'error': 'Username is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not password:
            return Response(
                {'error': 'Password is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = authenticate(username=username, password=password)
        
        if not user:
            return Response(
                {'error': 'Invalid username or password. Please verify your credentials and try again.'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        if not user.is_active:
            return Response(
                {'error': 'This account has been deactivated. Please contact the SIWES coordinator.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        })


class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        current_password = serializer.validated_data['current_password']
        new_password = serializer.validated_data['new_password']

        if not user.check_password(current_password):
            return Response(
                {'error': 'Current password is incorrect.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.set_password(new_password)
        user.save()

        return Response({
            'message': 'Password has been updated successfully.'
        }, status=status.HTTP_200_OK)


class NotificationSettingsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        pref, _ = NotificationPreference.objects.get_or_create(user=request.user)
        serializer = NotificationPreferenceSerializer(pref)
        return Response(serializer.data)

    def put(self, request):
        return self.patch(request)

    def patch(self, request):
        pref, _ = NotificationPreference.objects.get_or_create(user=request.user)
        serializer = NotificationPreferenceSerializer(pref, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class CustomPasswordResetView(ResetPasswordRequestToken):
    """
    Request a password reset token via branded email
    """
    def post(self, request, *args, **kwargs):
        email = request.data.get('email', '').strip()
        
        if not email:
            return Response(
                {'error': 'Email address is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            # Don't reveal user existence for security
            return Response({
                'message': 'If an account matches this email, a reset link has been dispatched.'
            }, status=status.HTTP_200_OK)
        
        # Invalidate old tokens
        ResetPasswordToken.objects.filter(user=user).delete()
        
        # Create new token
        token = ResetPasswordToken.objects.create(
            user=user,
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            ip_address=request.META.get('REMOTE_ADDR', ''),
        )
        
        frontend_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:3000')
        reset_url = f"{frontend_url.rstrip('/')}/reset-password?token={token.key}"
        
        try:
            send_password_reset_dispatch(user, reset_url)
        except Exception as e:
            logger.error(f"Failed to dispatch password reset email to {user.email}: {e}")
        
        return Response({
            'message': 'If an account matches this email, a reset link has been dispatched.'
        }, status=status.HTTP_200_OK)


class CustomPasswordResetConfirmView(ResetPasswordConfirm):
    """
    Confirm password reset with token
    """
    def post(self, request, *args, **kwargs):
        token_key = request.data.get('token', '').strip()
        password = request.data.get('password', '')
        
        if not token_key:
            return Response(
                {'error': 'Reset token is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not password:
            return Response(
                {'error': 'New password is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if len(password) < 8:
            return Response(
                {'error': 'Password must be at least 8 characters long.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            token = ResetPasswordToken.objects.get(key=token_key)
            
            from datetime import timedelta
            from django.utils import timezone
            
            if token.created_at + timedelta(hours=24) < timezone.now():
                token.delete()
                return Response(
                    {'error': 'This password reset link has expired. Please request a new one.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            user = token.user
            user.set_password(password)
            user.save()
            
            # Delete token
            token.delete()
            
            return Response({
                'message': 'Password has been reset successfully. You may now sign in.'
            }, status=status.HTTP_200_OK)
            
        except ResetPasswordToken.DoesNotExist:
            return Response(
                {'error': 'Invalid or already used password reset token.'},
                status=status.HTTP_400_BAD_REQUEST
            )