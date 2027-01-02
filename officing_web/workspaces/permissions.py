from rest_framework.permissions import BasePermission
from django.conf import settings

class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        if request.user.is_anonymous:
            return settings.DEBUG

        return request.user.groups.filter(name="Admin").exists()

class CanCreateWorkspace(BasePermission):
    def has_permission(self, request, view):
        if request.user.is_anonymous:
            return settings.DEBUG

        return request.user.groups.filter(name__in = ["Admin", "Moderator"]).exists()

class CanUpdateWorkspace(BasePermission):
    def has_permission(self, request, view):
        if request.user.is_anonymous:
            return settings.DEBUG

        return request.user.groups.filter(name__in = ["Admin", "Moderator"]).exists()

class CanDeleteWorkspace(BasePermission):
    def has_permission(self, request, view):
        if request.user.is_anonymous:
            return settings.DEBUG

        return request.user.groups.filter(name="Admin").exists()