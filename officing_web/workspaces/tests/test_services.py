from decimal import Decimal

from django.test import TestCase

from officing_web.owners.models import Owner
from officing_web.workspaces.models import Workspace
from officing_web.workspaces.permissions import UserRole
from officing_web.workspaces.tests.fakes import FakeWorkspaceRepository
from officing_web.workspaces.services import WorkspaceService
from officing_web.workspaces.exceptions import (
    WorkspaceNotFoundError,
    WorkspacePermissionError,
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
        #debug
        print("Workspace ID:", self.workspace.id)
        print("Repository workspaces:", self.repository.workspaces)
        print("Found workspace:", self.repository.get_by_id(1))

    # CREATE
    def test_admin_can_create_workspace(self):
        result = self.service.create_workspace(
            self.workspace_data,
            UserRole.ADMIN,
        )

        self.assertIsNotNone(result.id)
        self.assertEqual(result.city, "Gdańsk")

    def test_moderator_cant_create_workspace(self):
        with self.assertRaises(WorkspacePermissionError):
            self.service.create_workspace(
                self.workspace_data,
                UserRole.MODERATOR,
            )

    def test_user_cannot_create_workspace(self):
        with self.assertRaises(WorkspacePermissionError):
            self.service.create_workspace(
                self.workspace_data,
                UserRole.USER,
            )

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
                UserRole.ADMIN,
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
    def test_admin_can_update_workspace(self):
        result = self.service.update_workspace(
            self.workspace.id,
            {"daily_rate": Decimal("250.00")},
            UserRole.ADMIN,
        )

        self.assertEqual(result.daily_rate, Decimal("250.00"))

    def test_moderator_can_update_workspace(self):
        result = self.service.update_workspace(
            self.workspace.id,
            {"daily_rate": Decimal("250.00")},
            UserRole.MODERATOR,
        )

        self.assertEqual(result.daily_rate, Decimal("250.00"))

    def test_user_cannot_update_workspace(self):
        with self.assertRaises(WorkspacePermissionError):
            self.service.update_workspace(
                self.workspace.id,
                {"daily_rate": Decimal("250.00")},
                UserRole.USER,
            )

    def test_user_can_change_workspace_availability(self):
        result = self.service.update_workspace(
            self.workspace.id,
            {"is_available": False},
            UserRole.MODERATOR,
        )

        self.assertFalse(result.is_available)

    def test_deleted_workspace_cannot_be_updated(self):
        self.workspace.is_deleted = True
        old_price = self.workspace.daily_rate

        with self.assertRaises(WorkspaceNotFoundError):
            self.service.update_workspace(
                self.workspace.id,
                {"daily_rate": Decimal("250.00")},
                UserRole.ADMIN,
            )

        self.assertEqual(self.workspace.daily_rate, old_price)

    #DELETE
    def test_admin_can_delete_available_workspace(self):
        result = self.service.delete_workspace(
            self.workspace.id,
            UserRole.ADMIN,
        )

        self.assertTrue(result)
        self.assertTrue(self.workspace.is_deleted)

    def test_moderator_can_delete_available_workspace(self):
        result = self.service.delete_workspace(
            self.workspace.id,
            UserRole.MODERATOR,
        )

        self.assertTrue(result)
        self.assertTrue(self.workspace.is_deleted)

    def test_user_cannot_delete_workspace(self):
        with self.assertRaises(WorkspacePermissionError):
            self.service.delete_workspace(
                self.workspace.id,
                UserRole.USER,
            )

    def test_delete_nonexistent_workspace_raises_error(self):
        with self.assertRaises(WorkspaceNotFoundError):
            self.service.delete_workspace(
                99999,
                UserRole.ADMIN,
            )

    def test_delete_unavailable_workspace_raises_error(self):
        self.workspace.is_available = False

        with self.assertRaises(WorkspaceUnavailableError):
            self.service.delete_workspace(
                self.workspace.id,
                UserRole.ADMIN,
            )

        self.assertFalse(self.workspace.is_deleted)