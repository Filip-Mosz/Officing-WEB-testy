from decimal import Decimal

from django.test import TestCase

from officing_web.owners.models import Owner
from officing_web.workspaces.models import Workspace
from officing_web.workspaces.tests.fakes import FakeWorkspaceRepository
from officing_web.workspaces.services import WorkspaceService
from officing_web.workspaces.exceptions import (
    WorkspaceAlreadyExistsError,
    WorkspaceNotFoundError,
    WorkspaceUnavailableError,
)

class WorkspaceServiceTest(TestCase):

    def setUp(self):
        self.owner = Owner(id=1, name="Johann Hewelcke")

        self.workspace = Workspace(
            id=1,
            city="Gdynia",
            street="Świętojańska",
            street_number="54",
            postal_code="81-393",
            daily_rate=Decimal("200.00"),
            deposit=Decimal("50.00"),
            owner=self.owner,
            is_available=True,
            is_deleted=False,
        )

        self.repository = FakeWorkspaceRepository(
            [self.workspace]
        )
        self.service = WorkspaceService(self.repository)

        self.workspace_data = {
            "city": "Gdańsk",
            "street": "Długa",
            "street_number": "10",
            "postal_code": "80-827",
            "daily_rate": Decimal("150.00"),
            "deposit": Decimal("30.00"),
            "owner": self.owner,
        }

    # CREATE
    def test_create_workspace(self):
        result = self.service.create_workspace(
            self.workspace_data,
        )

        self.assertIsNotNone(result.id)
        self.assertEqual(result.city, "Gdańsk")
        self.assertEqual(result.owner, self.owner)

    def test_create_rejects_duplicate_address(self):
        duplicate_data = {
            **self.workspace_data,
            "city": "gdynia",
            "street": "ŚWIĘTOJAŃSKA",
            "street_number": "54",
            "postal_code": "81-393",
        }

        from officing_web.workspaces.exceptions import (
            WorkspaceAlreadyExistsError,
        )

        with self.assertRaises(WorkspaceAlreadyExistsError):
            self.service.create_workspace(
                duplicate_data,
            )

    # READ
    def test_get_workspaces_returns_active_workspaces(self):
        result = self.service.get_workspaces()

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].id, self.workspace.id)

    def test_get_workspace_returns_active_workspace(self):
        result = self.service.get_workspace(self.workspace.id)

        self.assertEqual(result, self.workspace)

    def test_get_workspace_raises_for_nonexistent_workspace(self):
        with self.assertRaises(WorkspaceNotFoundError):
            self.service.get_workspace(99999)

    #UPDATE
    def test_user_can_change_workspace_availability(self):
        result = self.service.update_workspace(
            self.workspace.id,
            {"is_available": False},
        )

        self.assertFalse(result.is_available)

    def test_deleted_workspace_cannot_be_updated(self):
        self.workspace.is_deleted = True
        old_price = self.workspace.daily_rate

        with self.assertRaises(WorkspaceNotFoundError):
            self.service.update_workspace(
                self.workspace.id,
                {"daily_rate": Decimal("250.00")},
            )

        self.assertEqual(self.workspace.daily_rate, old_price)

    def test_update_workspace_changes_daily_rate(self):
        result = self.service.update_workspace(
            self.workspace.id,
            {"daily_rate": Decimal("250.00")},
        )

        self.assertEqual(result.daily_rate, Decimal("250.00"))

    #DELETE
    def test_delete_nonexistent_workspace_raises_error(self):
        with self.assertRaises(WorkspaceNotFoundError):
            self.service.delete_workspace(
                99999,
            )

    def test_delete_unavailable_workspace_raises_error(self):
        self.workspace.is_available = False

        with self.assertRaises(WorkspaceUnavailableError):
            self.service.delete_workspace(
                self.workspace.id,
            )

        self.assertFalse(self.workspace.is_deleted)

    def test_delete_available_workspace(self):
        result = self.service.delete_workspace(
            self.workspace.id,
        )

        self.assertTrue(result)
        self.assertTrue(self.workspace.is_deleted)