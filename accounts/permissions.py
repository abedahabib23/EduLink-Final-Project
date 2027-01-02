from rest_framework.permissions import BasePermission


class IsStudent(BasePermission):
    message = 'Only students can use this'

    def has_permission(self, request, view):
        return hasattr(request.user, 'profile') and request.user.profile.is_student
