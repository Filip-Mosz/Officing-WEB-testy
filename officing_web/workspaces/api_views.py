from unittest import result

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from officing_web.workspaces.repositories import DjangoWorkspaceRepository
from officing_web.workspaces.services import WorkspaceService
from officing_web.workspaces.permissions import UserRole
from officing_web.workspaces.exceptions import WorkspacePermissionError

from officing_web.workspaces.serializers import (
    CreateWorkspaceSerializer,
    UpdateWorkspaceSerializer,
    WorkspaceResponseSerializer,
    WorkspaceListResponseSerializer,
    PaginationQuerySerializer,
)

def get_workspace_service():
    repository = DjangoWorkspaceRepository()
    return WorkspaceService(repository)

def get_user_role(request):
    role_value = request.query_params.get("role")

    if not role_value:
        raise WorkspacePermissionError("Role parameter is required")

    try:
        return UserRole(role_value.lower())
    except ValueError:
        raise WorkspacePermissionError("Invalid user role")

class WorkspaceListCreateView(APIView):

    def get(self, request):
        service = get_workspace_service()

        query_serializer = PaginationQuerySerializer(data=request.query_params)
        query_serializer.is_valid(raise_exception=True)

        page = query_serializer.validated_data["page"]
        page_size = query_serializer.validated_data["page_size"]

        result = service.get_paginated_workspaces(page=page, page_size=page_size)

        response_data ={
            "workspaces": result.items,
            "page": result.page,
            "page_size": result.page_size,
            "total_results": result.total_items,
            "has_next": result.has_next,
        }

        serializer = WorkspaceListResponseSerializer(instance=response_data)

        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        service = get_workspace_service()
        user_role = get_user_role(request)

        serializer = CreateWorkspaceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        workspace = service.create_workspace(
            data=serializer.validated_data,
            user_role=user_role,
        )

        response_serializer = WorkspaceResponseSerializer(instance=workspace)

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )

class WorkspaceDetailView(APIView):

    def get(self, request, workspace_id):
        service = get_workspace_service()

        workspace = service.get_workspace(workspace_id)

        serializer = WorkspaceResponseSerializer(
            instance=workspace
        )

        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, workspace_id):
        service = get_workspace_service()
        user_role = get_user_role(request)

        serializer = UpdateWorkspaceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        workspace = service.update_workspace(
            workspace_id=workspace_id,
            data=serializer.validated_data,
            user_role=user_role,
        )

        response_serializer = WorkspaceResponseSerializer(
            instance=workspace
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_200_OK,
        )

    def delete(self, request, workspace_id):
        service = get_workspace_service()
        user_role = get_user_role(request)

        service.delete_workspace(
            workspace_id=workspace_id,
            user_role=user_role,
        )

        return Response(status=status.HTTP_204_NO_CONTENT)