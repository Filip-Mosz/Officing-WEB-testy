from rest_framework import status
from rest_framework.views import exception_handler
from rest_framework.exceptions import APIException

from officing_web.workspaces.exceptions import (
    WorkspaceAlreadyExistsError,
    WorkspaceNotFoundError,
    WorkspacePermissionError,
    WorkspaceUnavailableError,
    WorkspaceValidationError,
)

class WorkspaceAPIException(APIException):
    def __init__(self, detail, status_code, code):
        self.status_code = status_code
        self.default_code = code
        super().__init__(detail=detail, code=code)

def custom_exception_handler(exc, context):

    workspace_errors = {
        WorkspaceNotFoundError: (status.HTTP_404_NOT_FOUND, "not_found",),
        WorkspaceValidationError: (status.HTTP_400_BAD_REQUEST, "validation_error",),
        WorkspacePermissionError: (status.HTTP_403_FORBIDDEN, "permission_denied", ),
        WorkspaceAlreadyExistsError: (status.HTTP_409_CONFLICT, "already_exists",),
        WorkspaceUnavailableError: (status.HTTP_409_CONFLICT, "workspace_unavailable",),
    }

    for exception_class, (status_code, code) in workspace_errors.items():
        if isinstance(exc, exception_class):
            exc = WorkspaceAPIException(
                detail=str(exc),
                status_code=status_code,
                code=code,
            )
            break

    response = exception_handler(exc, context)

    if response is None:
        return None

    details = response.data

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
            "code": error_codes.get(
                response.status_code,
                "api_error",
            ),
            "message": messages.get(
                response.status_code,
                "An API error occurred.",
            ),
            "details": details,
        }
    }

    return response