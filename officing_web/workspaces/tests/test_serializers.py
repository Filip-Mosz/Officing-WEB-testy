from decimal import Decimal

from django.test import SimpleTestCase

from officing_web.workspaces.serializers import (
    CreateWorkspaceSerializer,
    UpdateWorkspaceSerializer,
    WorkspaceResponseSerializer,
    WorkspaceListResponseSerializer,
    PaginationQuerySerializer,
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

class PaginationQuerySerializerTests(SimpleTestCase):
    def test_valid_pagination_parameters(self):
        serializer = PaginationQuerySerializer(data={
            "page": 1,
            "page_size": 10,
        })

        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_page_defaults_to_one(self):
        serializer = PaginationQuerySerializer(data={})

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["page"], 1)

    def test_page_size_defaults_to_ten(self):
        serializer = PaginationQuerySerializer(data={})

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["page_size"], 10)

    def test_page_size_cannot_be_zero(self):
        serializer = PaginationQuerySerializer(data={
            "page": "1",
            "page_size": "0",
        })

        self.assertFalse(serializer.is_valid())
        self.assertIn("page_size", serializer.errors)

    def test_page_size_cannot_exceed_one_hundred(self):
        serializer = PaginationQuerySerializer(data={
            "page": "1",
            "page_size": "101",
        })

        self.assertFalse(serializer.is_valid())
        self.assertIn("page_size", serializer.errors)

    def test_page_size_can_be_one_hundred(self):
        serializer = PaginationQuerySerializer(data={
            "page": "1",
            "page_size": "100",
        })

        self.assertTrue(serializer.is_valid(), serializer.errors)

class WorkspaceListResponseSerializerTests(SimpleTestCase):

    def setUp(self):
        self.workspace =Workspace(
            id=1,
            city="Gdynia",
            street="Świętojańska",
            street_number="54",
            postal_code="81-393",
            daily_rate=Decimal("200.00"),
            deposit=Decimal("0.00"),
            is_available=True,
        )

        self.valid_data = {
            "workspaces": [self.workspace],
            "page": 1,
            "page_size": 10,
            "total_results": 25,
            "has_next": True,
        }

    def test_response_contains_expected_fields(self):
        serializer = WorkspaceListResponseSerializer(instance=self.valid_data)

        self.assertEqual(
            set(serializer.data.keys()),
            {
                "workspaces",
                "page",
                "page_size",
                "total_results",
                "has_next",
                "owner"
            }
        )

    def test_response_contains_workspace_list(self):
        serializer = WorkspaceListResponseSerializer(instance=self.valid_data)

        self.assertEqual(len(serializer.data["workspaces"]), 1)
        self.assertEqual(serializer.data["workspaces"][0]["id"], 1)

    def test_response_contains_pagination_metadata(self):
        serializer = WorkspaceListResponseSerializer(instance=self.valid_data)

        self.assertEqual(serializer.data["page"], 1)
        self.assertEqual(serializer.data["page_size"], 10)
        self.assertEqual(serializer.data["total_results"], 25)
        self.assertTrue(serializer.data["has_next"])

    def test_empty_workspace_list_is_supported(self):
        data = self.valid_data.copy()
        data["workspaces"] = []
        data["total_results"] = 0
        data["has_next"] = False

        serializer = WorkspaceListResponseSerializer(instance=data)

        self.assertEqual(serializer.data["workspaces"], [])
        self.assertEqual(serializer.data["total_results"], 0)
        self.assertFalse(serializer.data["has_next"])