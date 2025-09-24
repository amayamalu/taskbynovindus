from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.models import User
from .models import Task
from .serializers import TaskSerializer, TaskUpdateSerializer
from .forms import UserCreateForm, TaskForm
from django.contrib.auth.decorators import user_passes_test, login_required
class UserTasksListAPIView(generics.ListAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        return Task.objects.filter(assigned_to=self.request.user)
class TaskUpdateAPIView(generics.UpdateAPIView):
    serializer_class = TaskUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_url_kwarg = 'pk'
    queryset = Task.objects.all()
    def get_object(self):
        obj = get_object_or_404(Task, pk=self.kwargs.get('pk'))
        if obj.assigned_to != self.request.user and not (self.request.user.is_staff or self.request.user.is_superuser):
            raise permissions.PermissionDenied('You do not have permission to update this task.')
        return obj
    def put(self, request, *args, **kwargs):
        obj = self.get_object()
        serializer = self.get_serializer(obj, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        if serializer.validated_data.get('status') == 'COMPLETED':
            obj.completion_report = serializer.validated_data.get('completion_report')
            obj.worked_hours = serializer.validated_data.get('worked_hours')
            obj.status = 'COMPLETED'
            obj.save()
        return Response(TaskSerializer(obj).data)
class TaskReportAPIView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = TaskSerializer
    lookup_url_kwarg = 'pk'
    queryset = Task.objects.all()
    def get(self, request, *args, **kwargs):
        task = self.get_object()
        if not (request.user.is_staff or request.user.is_superuser):
            return Response({'detail': 'Only Admins and SuperAdmins can view task reports.'}, status=status.HTTP_403_FORBIDDEN)
        if task.status != 'COMPLETED':
            return Response({'detail': 'Report is available only for completed tasks.'}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'completion_report': task.completion_report, 'worked_hours': task.worked_hours})
def is_superadmin(user):
    return user.is_superuser
def is_admin(user):
    return user.is_staff and not user.is_superuser
@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser)
def admin_panel(request):
    user = request.user
    context = {
        'is_superadmin': user.is_superuser,
        'users': User.objects.all() if user.is_superuser else User.objects.filter(is_staff=False),
        'admins': User.objects.filter(is_staff=True, is_superuser=False) if user.is_superuser else None,
        'tasks': Task.objects.all() if user.is_superuser else Task.objects.filter(assigned_to__in=User.objects.filter(is_staff=False))
    }
    if not user.is_superuser and user.is_staff:
        context['tasks'] = Task.objects.filter(assigned_to__is_staff=False)
    return render(request, 'tasks/admin_panel.html', context)
@login_required
@user_passes_test(is_superadmin)
def manage_users(request):
    if request.method == 'POST':
        form = UserCreateForm(request.POST)
        if form.is_valid():
            user = form.save()
            return redirect('manage_users')
    else:
        form = UserCreateForm()
    users = User.objects.all()
    return render(request, 'tasks/admin_manage_users.html', {'users': users, 'form': form})
@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser)
def manage_tasks(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('manage_tasks')
    else:
        form = TaskForm()
    if request.user.is_superuser:
        tasks = Task.objects.all()
    else:
        tasks = Task.objects.filter(assigned_to__is_staff=False)
    return render(request, 'tasks/admin_manage_tasks.html', {'tasks': tasks, 'form': form})
@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser)
def task_reports_view(request):
    if request.user.is_superuser:
        tasks = Task.objects.filter(status='COMPLETED')
    else:
        tasks = Task.objects.filter(status='COMPLETED', assigned_to__is_staff=False)
    return render(request, 'tasks/admin_task_reports.html', {'tasks': tasks})
