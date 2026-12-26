from django.test import SimpleTestCase
from rest_framework.exceptions import ValidationError
from rest_framework.test import APIRequestFactory

from officing_web.workspaces.api_exceptions import custom_exception_handler

class CustomExceptionHandlerTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.request = self.factory.post("/api/workspaces/")

    def test_validation_error_has_standard_format(self):
        error = ValidationError({
            "postal_code": [
                "Postal code must have format NN-NNN."
            ]
        })

        response = custom_exception_handler(error, {
            "request": self.request,
            "view": None,
        },)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.data,
            {
                "error": {
                    "code": "validation_error",
                    "message": "Request validation failed.",
                    "details": {
                        "postal_code": [
                            "Postal code must have format NN-NNN."
                        ]
                    },
                }
            },
        )

    def test_validation_error_preserves_field_details(self):
        error = ValidationError({
            "daily_rate": ["Ensure this value is greater than 0.01."]
        })

        response = custom_exception_handler(
            error,
            {
                "request": self.request,
                "view": None,
            },
        )

        self.assertIn("daily_rate", response.data["error"]["details"])