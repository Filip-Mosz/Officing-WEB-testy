import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

from officing_web.workspaces.exceptions import (
    WorkspaceAlreadyExistsError,
    WorkspaceNotFoundError,
    WorkspacePermissionError,
    WorkspaceUnavailableError,
    WorkspaceValidationError,
)

logger = logging.getLogger("officing_web")


def custom_exception_handler(exc, context):

    workspace_errors = {
        WorkspaceNotFoundError: (
            status.HTTP_404_NOT_FOUND,
            "not_found",
            "Resource not found.",
        ),
        WorkspaceValidationError: (
            status.HTTP_400_BAD_REQUEST,
            "validation_error",
            "Request validation failed.",
        ),
        WorkspacePermissionError: (
            status.HTTP_403_FORBIDDEN,
            "permission_denied",
            "Permission denied.",
        ),
        WorkspaceAlreadyExistsError: (
            status.HTTP_409_CONFLICT,
            "already_exists",
            "Workspace with this address already exists.",
        ),
        WorkspaceUnavailableError: (
            status.HTTP_409_CONFLICT,
            "workspace_unavailable",
            "Workspace is unavailable.",
        ),
    }

    for exception_class, (status_code, code, message) in workspace_errors.items():
        if isinstance(exc, exception_class):
            return Response(
                {
                    "error": {
                        "code": code,
                        "message": message,
                        "details": str(exc),
                    }
                },
                status=status_code,
            )

    response = exception_handler(exc, context)

    if response is None:
        logger.error(
            "Unexpected API exception occurred.",
            exc_info=(type(exc), exc, exc.__traceback__),
        )

        return Response(
            {
                "error": {
                    "code": "internal_server_error",
                    "message": "An unexpected error occurred.",
                    "details": None,
                }
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    error_codes = {
        400: "validation_error",
        401: "authentication_error",
        403: "permission_denied",
        404: "not_found",
        409: "conflict",
    }

    messages = {
        400: "Request validation failed.",
        401: "Authentication required.",
        403: "Permission denied.",
        404: "Resource not found.",
        409: "Resource conflict.",
    }

    response.data = {
        "error": {
            "code": error_codes.get(response.status_code, "api_error"),
            "message": messages.get(
                response.status_code,
                "An API error occurred.",
            ),
            "details": response.data,
        }
    }

    return response