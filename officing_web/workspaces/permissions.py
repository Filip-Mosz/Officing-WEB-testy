from rest_framework.permissions import BasePermission

class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.groups.filter(name="Admin").exists()

class CanCreateWorkspace(BasePermission):
    def has_permission(self, request, view):
        return request.user.groups.filter(name__in = ["Admin", "Moderator"]).exists()

class CanUpdateWorkspace(BasePermission):
    def has_permission(self, request, view):
        return request.user.groups.filter(name__in = ["Admin", "Moderator"]).exists()

class CanDeleteWorkspace(BasePermission):
    def has_permission(self, request, view):
        return request.user.groups.filter(name="Admin").exists()