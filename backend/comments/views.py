from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from .models import Comment
from .serializers import CommentSerializer
from studios.permissions import IsClientViewer, IsStudioMember


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsClientViewer()]
        return [IsAuthenticated(), IsStudioMember()]

    def get_queryset(self):
        return Comment.objects.filter(
            task_id=self.kwargs['task_pk'],
            task__project_id=self.kwargs['project_pk'],
            task__project__studio_id=self.kwargs['studio_pk'],
            task__project__studio__members__user=self.request.user,
            parent=None
        )

    def perform_create(self, serializer):
        from tasks.models import Task
        task = Task.objects.filter(
            pk=self.kwargs['task_pk'],
            project_id=self.kwargs['project_pk'],
            project__studio_id=self.kwargs['studio_pk'],
            project__studio__members__user=self.request.user
        ).first()
        if task is None:
            raise PermissionDenied('You cannot comment on this task.')

        parent = serializer.validated_data.get('parent')
        if parent and parent.task_id != task.id:
            raise ValidationError({'parent': 'Reply parent must belong to this task.'})

        serializer.save(task=task, author=self.request.user)
