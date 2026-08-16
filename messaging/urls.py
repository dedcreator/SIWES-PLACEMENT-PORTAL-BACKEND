from django.urls import path
from . import views

urlpatterns = [
    path('conversations/', views.ConversationListView.as_view(), name='conversations'),
    path('<int:application_id>/messages/', views.MessageListView.as_view(), name='messages'),
]