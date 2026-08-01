from rest_framework import viewsets, parsers
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from studios.permissions import IsClientViewer, IsProjectLead, IsStudioMember
from drf_spectacular.utils import extend_schema, OpenApiParameter

from .models import Task, Attachment
from .serializers import TaskSerializer, AttachmentSerializer
from .filters import TaskFilter


@extend_schema(parameters=[
    OpenApiParameter(name='stage', description='Filter by stage', required=False, type=str),
    OpenApiParameter(name='priority', description='Filter by priority', required=False, type=str),
    OpenApiParameter(name='assignee', description='Filter by assignee user ID', required=False, type=int),
    OpenApiParameter(name='deadline_before', description='Filter tasks due before date (YYYY-MM-DD)', required=False, type=str),
    OpenApiParameter(name='deadline_after', description='Filter tasks due after date (YYYY-MM-DD)', required=False, type=str),
])
class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = TaskFilter
    search_fields = ['title', 'description']
    ordering_fields = ['priority', 'deadline', 'created_at']
    ordering = ['-created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsProjectLead()]
        return [IsAuthenticated(), IsStudioMember()]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.action in ['create', 'update', 'partial_update']:
            from projects.models import Project
            context['project'] = Project.objects.filter(
                pk=self.kwargs['project_pk'],
                studio_id=self.kwargs['studio_pk'],
                studio__members__user=self.request.user
            ).first()
        return context

    def get_queryset(self):
        return Task.objects.filter(
            project_id=self.kwargs['project_pk'],
            project__studio_id=self.kwargs['studio_pk'],
            project__studio__members__user=self.request.user
        )

    def perform_create(self, serializer):
        from projects.models import Project
        project = Project.objects.filter(
            pk=self.kwargs['project_pk'],
            studio_id=self.kwargs['studio_pk'],
            studio__members__user=self.request.user
        ).first()
        if project is None:
            raise PermissionDenied('You cannot create tasks in this project.')
        serializer.save(project=project, created_by=self.request.user)


class AttachmentViewSet(viewsets.ModelViewSet):
    serializer_class = AttachmentSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [parsers.MultiPartParser, parsers.FormParser]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsClientViewer()]
        return [IsAuthenticated(), IsStudioMember()]

    def get_queryset(self):
        return Attachment.objects.filter(
            task_id=self.kwargs['task_pk'],
            task__project_id=self.kwargs['project_pk'],
            task__project__studio_id=self.kwargs['studio_pk'],
            task__project__studio__members__user=self.request.user
        )

    def perform_create(self, serializer):
        task = Task.objects.filter(
            pk=self.kwargs['task_pk'],
            project_id=self.kwargs['project_pk'],
            project__studio_id=self.kwargs['studio_pk'],
            project__studio__members__user=self.request.user
        ).first()
        if task is None:
            raise PermissionDenied('You cannot add attachments to this task.')
        serializer.save(task=task, added_by=self.request.user)
