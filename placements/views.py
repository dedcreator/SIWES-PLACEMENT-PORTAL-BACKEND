from rest_framework import viewsets, permissions, filters, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Placement
from .serializers import PlacementSerializer

class PlacementViewSet(viewsets.ModelViewSet):
    serializer_class = PlacementSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'state']
    search_fields = ['title', 'description', 'location', 'company__company_name', 'requirements']
    ordering_fields = ['created_at', 'deadline', 'slots']
    
    def get_queryset(self):
        queryset = Placement.objects.select_related('company', 'company__user').all()
        user = self.request.user
        
        # If company specifically wants only their own (or by default in company mode unless scope=all)
        scope = self.request.query_params.get('scope')
        if user.is_authenticated and user.role == 'company' and scope != 'all':
            return queryset.filter(company__user=user)
        
        return queryset
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]
    
    def perform_create(self, serializer):
        if not self.request.user.is_authenticated:
            raise PermissionDenied("Authentication required")
        
        if self.request.user.role not in ['company', 'coordinator']:
            raise PermissionDenied("Only companies or coordinators can create placements")
        
        try:
            company = self.request.user.company_profile
        except Exception:
            from accounts.models import Company
            company = Company.objects.get(user=self.request.user)
        
        serializer.save(company=company)

    def perform_update(self, serializer):
        user = self.request.user
        instance = self.get_object()
        if user.role != 'coordinator' and instance.company.user != user:
            raise PermissionDenied("You do not have permission to modify this placement.")
        serializer.save()

    def perform_destroy(self, instance):
        user = self.request.user
        if user.role != 'coordinator' and instance.company.user != user:
            raise PermissionDenied("You do not have permission to delete this placement.")
        instance.delete()
    
    @action(detail=False, methods=['get'])
    def open(self, request):
        """Get all open placements available for application"""
        placements = Placement.objects.filter(status='open').select_related('company', 'company__user')
        serializer = self.get_serializer(placements, many=True)
        return Response(serializer.data)