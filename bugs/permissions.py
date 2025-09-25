from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsReporterOrAssignee(BasePermission):
    """
    Only reporter or assignee can update an issue.
    Read-only for everyone else.
    """
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return obj.reporter == request.user or obj.assignee == request.user
