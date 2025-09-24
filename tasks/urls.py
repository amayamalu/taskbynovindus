from django.urls import path
from . import views
urlpatterns = [
    path('tasks/', views.UserTasksListAPIView.as_view(), name='api_user_tasks'),
    path('tasks/<int:pk>/', views.TaskUpdateAPIView.as_view(), name='api_task_update'),
    path('tasks/<int:pk>/report/', views.TaskReportAPIView.as_view(), name='api_task_report'),
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('admin-panel/users/', views.manage_users, name='manage_users'),
    path('admin-panel/tasks/', views.manage_tasks, name='manage_tasks'),
    path('admin-panel/reports/', views.task_reports_view, name='task_reports'),
]
