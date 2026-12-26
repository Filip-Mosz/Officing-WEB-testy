from rest_framework import status
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is None:
        return None

    details = response.data

    error_codes = {
        status.HTTP_400_BAD_REQUEST: "validation_error",
        status.HTTP_401_UNAUTHORIZED: "authentication_error",
        status.HTTP_403_FORBIDDEN: "permission_denied",
        status.HTTP_404_NOT_FOUND: "not_found",
    }

    messages = {
        status.HTTP_400_BAD_REQUEST: "Request validation failed.",
        status.HTTP_401_UNAUTHORIZED: "Authentication required.",
        status.HTTP_403_FORBIDDEN: "Permission denied.",
        status.HTTP_404_NOT_FOUND: "Resource not found.",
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