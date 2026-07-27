from rest_framework.permissions import BasePermission, SAFE_METHODS
from .models import StudioMember


def get_membership(user, studio_id):
    if not user or not user.is_authenticated or studio_id is None:
        return None
    return StudioMember.objects.filter(user=user, studio_id=studio_id).first()

def resolve_studio_id(obj):
    if obj.__class__.__name__ == 'Studio':
        return obj.id
    if hasattr(obj, 'studio_id'):
        return obj.studio_id
    if hasattr(obj, 'project'):
        return obj.project.studio_id
    if hasattr(obj, 'task'):
        return obj.task.project.studio_id
    return None

def view_studio_id(view):
    return view.kwargs.get('studio_pk')

def has_role(user, studio_id, roles):
    membership = get_membership(user, studio_id)
    return membership is not None and membership.role in roles


class IsStudioMember(BasePermission):
    def has_permission(self, request, view):
        studio_id = view_studio_id(view)
        if studio_id is None:
            return True
        return get_membership(request.user, studio_id) is not None

    def has_object_permission(self, request, view, obj):
        studio_id = resolve_studio_id(obj)
        membership = get_membership(request.user, studio_id)
        return membership is not None


class IsStudioAdmin(BasePermission):
    def has_permission(self, request, view):
        studio_id = view_studio_id(view)
        if studio_id is None:
            return True
        return has_role(request.user, studio_id, [StudioMember.ADMIN])

    def has_object_permission(self, request, view, obj):
        studio_id = resolve_studio_id(obj)
        return has_role(request.user, studio_id, [StudioMember.ADMIN])


class IsProjectLead(BasePermission):
    def has_permission(self, request, view):
        studio_id = view_studio_id(view)
        if studio_id is None:
            return True
        return has_role(request.user, studio_id, [StudioMember.ADMIN, StudioMember.LEAD])

    def has_object_permission(self, request, view, obj):
        studio_id = resolve_studio_id(obj)
        return has_role(request.user, studio_id, [StudioMember.ADMIN, StudioMember.LEAD])


class IsClientViewer(BasePermission):
    def has_permission(self, request, view):
        studio_id = view_studio_id(view)
        if studio_id is None:
            return True
        membership = get_membership(request.user, studio_id)
        if membership is None:
            return False
        if request.method in SAFE_METHODS:
            return True
        return membership.role != StudioMember.CLIENT

    def has_object_permission(self, request, view, obj):
        studio_id = resolve_studio_id(obj)
        membership = get_membership(request.user, studio_id)
        if membership is None:
            return False
        if request.method in SAFE_METHODS:
            return True
        return membership.role != StudioMember.CLIENT
