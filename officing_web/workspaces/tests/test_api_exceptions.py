from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory
from rest_framework.exceptions import ValidationError

from officing_web.workspaces.api_exceptions import custom_exception_handler
from officing_web.workspaces.exceptions import (
    WorkspaceAlreadyExistsError,
    WorkspaceUnavailableError,
)


class CustomExceptionHandlerTest(SimpleTestCase):

    def setUp(self):
        self.factory = APIRequestFactory()
        self.request = self.factory.get("/api/workspaces/")
        self.context = {
            "request": self.request,
            "view": None,
        }

    def test_validation_error_returns_400_with_details(self):
        exc = ValidationError({"daily_rate": ["Price must be greater than zero."]})

        response = custom_exception_handler(exc, self.context)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["error"]["code"], "validation_error")
        self.assertIn("daily_rate", response.data["error"]["details"])

    def test_duplicate_address_returns_409_with_specific_code(self):
        exc = WorkspaceAlreadyExistsError("Workspace with this address already exists.")

        response = custom_exception_handler(exc, self.context)

        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["error"]["code"], "already_exists")

    def test_unavailable_workspace_returns_409_with_specific_code(self):
        exc = WorkspaceUnavailableError("Unavailable Workspace cannot be deleted.")

        response = custom_exception_handler(exc, self.context)

        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["error"]["code"], "workspace_unavailable")

    def test_unexpected_exception_returns_generic_500(self):
        exc = RuntimeError("Internal database password: secret123")

        with self.assertLogs("officing_web", level="ERROR"):
            response = custom_exception_handler(exc, self.context)

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.data["error"]["code"], "internal_server_error")
        self.assertEqual(response.data["error"]["message"], "An unexpected error occurred.")
        self.assertNotIn("secret123", str(response.data))
        self.assertNotIn("RuntimeError", str(response.data))