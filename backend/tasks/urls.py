from rest_framework_nested import routers as nested_routers
from projects.urls import projects_router
from .views import TaskViewSet, AttachmentViewSet

# Tasks nested under projects: /studios/{s}/projects/{p}/tasks/
tasks_router = nested_routers.NestedDefaultRouter(projects_router, 'projects', lookup='project')
tasks_router.register('tasks', TaskViewSet, basename='project-tasks')

# Attachments nested under tasks: /studios/{s}/projects/{p}/tasks/{t}/attachments/
attachments_router = nested_routers.NestedDefaultRouter(tasks_router, 'tasks', lookup='task')
attachments_router.register('attachments', AttachmentViewSet, basename='task-attachments')

urlpatterns = tasks_router.urls + attachments_router.urls