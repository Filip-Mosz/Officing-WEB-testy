from decimal import Decimal

from django.test import SimpleTestCase

from officing_web.workspaces.serializers import (
    CreateWorkspaceSerializer,
    UpdateWorkspaceSerializer,
    WorkspaceResponseSerializer,
)
from officing_web.workspaces.models import Workspace

class CreateWorkspaceSerializerTest(SimpleTestCase):
    def setUp(self):
        self.valid_data = {
            "city": "Gdynia",
            "street": "Świętojańska",
            "street_number": "54",
            "postal_code": "81-393",
            "daily_rate": "200.00",
            "owner_id": 1,
        }

    def test_valid_data_is_accepted(self):
        serializer = CreateWorkspaceSerializer(data=self.valid_data)

        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_city_is_required(self):
        data = self.valid_data.copy()
        del data["city"]

        serializer = CreateWorkspaceSerializer(data=data)

        self.assertFalse(serializer.is_valid())
        self.assertIn("city", serializer.errors)

    def test_daily_rate_must_be_greater_than_zero(self):
        data = self.valid_data.copy()
        data["daily_rate"] = "0.00"

        serializer = CreateWorkspaceSerializer(data=data)

        self.assertFalse(serializer.is_valid())
        self.assertIn("daily_rate", serializer.errors)

    def test_deposit_cant_be_negative(self):
        data = self.valid_data.copy()
        data["deposit"] = "-10.00"

        serializer = CreateWorkspaceSerializer(data=data)

        self.assertFalse(serializer.is_valid())
        self.assertIn("deposit", serializer.errors)

    def test_deposit_defaults_to_zero(self):
        serializer = CreateWorkspaceSerializer(data=self.valid_data)

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(
            serializer.validated_data["deposit"],
            Decimal("0.00"),
        )

    def test_is_available_defaults_to_true(self):
        serializer = CreateWorkspaceSerializer(data=self.valid_data)

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertTrue(serializer.validated_data["is_available"])

    def test_invalid_postal_code_is_rejected(self): # works only with polish postal codes format
        data = self.valid_data.copy()
        data["postal_code"] = "81393"

        serializer = CreateWorkspaceSerializer(data=data)

        self.assertFalse(serializer.is_valid())
        self.assertIn("postal_code", serializer.errors)

class UpdateWorkspaceSerializerTests(SimpleTestCase):

    def setUp(self):
        self.valid_data = {
            "daily_rate": "250.00",
            "is_available": False,
        }

    def test_valid_data_is_accepted(self):
        serializer = UpdateWorkspaceSerializer(data=self.valid_data)

        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_daily_rate_is_required(self):
        data = self.valid_data.copy()
        del data["daily_rate"]

        serializer = UpdateWorkspaceSerializer(data=data)

        self.assertFalse(serializer.is_valid())
        self.assertIn("daily_rate", serializer.errors)

    def test_is_available_is_required(self):
        data = self.valid_data.copy()
        del data["is_available"]

        serializer = UpdateWorkspaceSerializer(data=data)

        self.assertFalse(serializer.is_valid())
        self.assertIn("is_available", serializer.errors)

    def test_daily_rate_must_be_greater_than_zero(self):
        data = self.valid_data.copy()
        data["daily_rate"] = "0.00"

        serializer = UpdateWorkspaceSerializer(data=data)

        self.assertFalse(serializer.is_valid())
        self.assertIn("daily_rate", serializer.errors)

class WorkspaceResponseSerializerTests(SimpleTestCase):

    def setUp(self):
        self.workspace = Workspace(
            id=1,
            city="Gdynia",
            street="Świętojańska",
            street_number="54",
            postal_code="81-393",
            daily_rate=Decimal("200.00"),
            deposit=Decimal("0.00"),
            is_available=True,
        )

    def test_response_contains_expected_fields(self):
        serializer = WorkspaceResponseSerializer(self.workspace)

        self.assertEqual(
            set(serializer.data.keys()),
            {
                "id",
                "address",
                "daily_rate",
                "deposit",
                "is_available",
            },
        )

    def test_address_is_formatted_correctly(self):
        serializer = WorkspaceResponseSerializer(self.workspace)

        self.assertEqual(
            serializer.data["address"],
            "Gdynia, Świętojańska 54, 81-393",
        )

    def test_decimal_values_are_serialized_as_strings(self):
        serializer = WorkspaceResponseSerializer(self.workspace)

        self.assertEqual(serializer.data["daily_rate"], "200.00")
        self.assertEqual(serializer.data["deposit"], "0.00")