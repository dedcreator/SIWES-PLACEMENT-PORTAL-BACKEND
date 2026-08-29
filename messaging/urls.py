from django.urls import path
from . import views

urlpatterns = [
    path('unread-count/', views.UnreadCountView.as_view(), name='messaging-unread-count'),
    path('conversations/', views.ConversationListView.as_view(), name='conversations'),
    path('<int:application_id>/messages/', views.MessageListView.as_view(), name='messages'),
    path('<int:application_id>/mark-read/', views.MarkConversationReadView.as_view(), name='mark-conversation-read'),
]