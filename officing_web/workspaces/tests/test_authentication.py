from decimal import Decimal

from django.contrib.auth.models import User, Group
from django.test import TestCase
from rest_framework.test import APIClient

from officing_web.owners.models import Owner
from officing_web.workspaces.models import Workspace

class WorkspaceAuthenticationTest(TestCase):
    def setUp(self):
        self.client = APIClient()

        #user groups
        self.admin_group, _ = Group.objects.get_or_create(name='Admin')
        self.moderator_group, _ = Group.objects.get_or_create(name='Moderator')
        self.user_group, _ = Group.objects.get_or_create(name='User')

        self.admin = User.objects.create_user(
            username="admin",
            password="adminpass123",
        )
        self.admin.groups.add(self.admin_group)

        self.moderator = User.objects.create_user(
            username="moderator",
            password="modpass123",
        )
        self.moderator.groups.add(self.moderator_group)

        self.user = User.objects.create_user(
            username="user",
            password="userpass123",
        )
        self.user.groups.add(self.user_group)

        self.owner = Owner.objects.create(name="Jakub Wejher")

        self.workspace = Workspace.objects.create(
            city="Wejherowo",
            street="Plac Jakuba Wejhera",
            street_number="5",
            postal_code="84-200",
            daily_rate=Decimal("100.00"),
            deposit=Decimal("20.00"),
            is_available=True,
            owner=self.owner,
        )

    def get_valid_create_data(self):
        return {
            "city": "Naantali",
            "street": "Kaivokatu",
            "street_number": "5",
            "postal_code": "21-100",
            "daily_rate": "120.00",
            "deposit": "20.00",
            "owner_id": self.owner.id,
        }

    def test_unknown_user_cannot_create_workspace(self):
        response = self.client.post(
            "/api/workspaces/",
            self.get_valid_create_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 401)

    def test_user_cannot_create_workspace(self):
        self.client.force_login(self.user)

        response = self.client.post(
            "/api/workspaces/",
            self.get_valid_create_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_moderator_cannot_delete_workspace(self):
        self.client.force_login(self.moderator)
        response = self.client.delete(f"/api/workspaces/{self.workspace.id}/")

        self.assertEqual(response.status_code, 403)

    def test_admin_can_delete_workspace(self):
        self.client.force_login(self.admin)

        response = self.client.delete(f"/api/workspaces/{self.workspace.id}/")

        self.assertEqual(response.status_code, 204)

        self.workspace.refresh_from_db()
        self.assertTrue(self.workspace.is_deleted)

    def test_user_cannot_impersonate_admin_using_request_parameters(self):
        self.client.force_login(self.user)

        response = self.client.post(
            f"/api/workspaces/?role=admin&user_id={self.admin.id}",
            self.get_valid_create_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 403)