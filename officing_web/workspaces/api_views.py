from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from officing_web.workspaces.repositories import DjangoWorkspaceRepository
from officing_web.workspaces.services import WorkspaceService
from officing_web.workspaces.permissions import (
    CanCreateWorkspace,
    CanUpdateWorkspace,
    CanDeleteWorkspace,
)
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

        serializer = CreateWorkspaceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        workspace = service.create_workspace(
            data=serializer.validated_data,
        )

        response_serializer = WorkspaceResponseSerializer(instance=workspace)

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )

    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method == "POST":
            return [CanCreateWorkspace()]

        if self.request.method == "PATCH":
            return [CanUpdateWorkspace()]

        if self.request.method == "DELETE":
            return [CanDeleteWorkspace()]

        return [IsAuthenticated()]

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

        serializer = UpdateWorkspaceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        workspace = service.update_workspace(
            workspace_id=workspace_id,
            data=serializer.validated_data,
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

        service.delete_workspace(
            workspace_id=workspace_id,
        )

        return Response(status=status.HTTP_204_NO_CONTENT)

    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method == "PATCH":
            return [CanUpdateWorkspace()]

        if self.request.method == "DELETE":
            return [CanDeleteWorkspace()]

        return []