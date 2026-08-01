from rest_framework import serializers
from .models import Task, Attachment


ALLOWED_TRANSITIONS = {
    'DRAFT':     ['REVIEW'],
    'REVIEW':    ['REVISION', 'APPROVED'],
    'REVISION':  ['REVIEW'],
    'APPROVED':  ['COMPLETED'],
    'COMPLETED': [],
}


class TaskSerializer(serializers.ModelSerializer):
    assignee_name = serializers.CharField(source='assignee.username', read_only=True)

    class Meta:
        model = Task
        fields = [
            'id', 'project', 'title', 'description', 'assignee', 'assignee_name',
            'stage', 'priority', 'deadline', 'tags', 'attachments',
            'created_by', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'project', 'created_by', 'created_at', 'updated_at','attachments']

    def validate(self, data):
        project = self.context.get('project') or getattr(self.instance, 'project', None)
        assignee = data.get('assignee')
        if assignee and project:
            is_member = project.studio.members.filter(user=assignee).exists()
            if not is_member:
                raise serializers.ValidationError({
                    'assignee': 'Assignee must be a member of this studio.'
                })

        if self.instance is not None and 'stage' in data:
            current_stage = self.instance.stage
            new_stage = data['stage']
            if current_stage != new_stage:
                allowed = ALLOWED_TRANSITIONS.get(current_stage, [])
                if new_stage not in allowed:
                    raise serializers.ValidationError({
                        'stage': f"Cannot move from {current_stage} to {new_stage}. "
                                 f"Allowed transitions: {allowed}"
                    })
        return data


class AttachmentSerializer(serializers.ModelSerializer):
    added_by_name = serializers.CharField(source='added_by.username', read_only=True)
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = Attachment
        fields = [
            'id', 'task', 'title', 'label', 'file', 'file_url',
            'added_by', 'added_by_name', 'created_at'
        ]
        read_only_fields = ['id', 'task', 'added_by', 'added_by_name', 'created_at', 'file_url']

    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and request:
            return request.build_absolute_uri(obj.file.url)
        return None
