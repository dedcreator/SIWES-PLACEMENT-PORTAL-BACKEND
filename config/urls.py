from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('api/placements/', include('placements.urls')),
    path('api/applications/', include('applications.urls')),
    path('api/tracking/', include('tracking.urls')),
    path('api/messaging/', include('messaging.urls')),
     path('api/auth/password-reset/', include('django_rest_passwordreset.urls', namespace='password_reset')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)