from decimal import Decimal

from django.contrib.auth.models import User, Group
from django.test import TestCase
from rest_framework.test import APIClient

from officing_web.owners.models import Owner
from officing_web.workspaces.models import Workspace


class WorkspaceSessionIntegrationTests(TestCase):

    def setUp(self):
        self.client = APIClient(enforce_csrf_checks=True)

        self.admin_group, _ = Group.objects.get_or_create(name="Admin")

        self.admin = User.objects.create_user(
            username="integration_admin",
            password="adminpass123",
        )
        self.admin.groups.add(self.admin_group)

        self.owner = Owner.objects.create(name="Integration Owner")

        self.workspace = Workspace.objects.create(
            city="Gdynia",
            street="Świętojańska",
            street_number="10",
            postal_code="81-391",
            daily_rate=Decimal("100.00"),
            deposit=Decimal("20.00"),
            is_available=True,
            owner=self.owner,
        )

    def login_admin(self):
        return self.client.login(
            username="integration_admin",
            password="adminpass123",
        )

    def get_valid_create_data(self):
        return {
            "city": "Sopot",
            "street": "Bohaterów Monte Cassino",
            "street_number": "5",
            "postal_code": "81-767",
            "daily_rate": "120.00",
            "deposit": "30.00",
            "owner_id": self.owner.id,
        }

    def test_authenticated_session_can_get_workspaces(self):
        login_successful = self.login_admin()

        self.assertTrue(login_successful)
        self.assertIn("sessionid", self.client.cookies)

        response = self.client.get("/api/workspaces/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/json")

        response_data = response.json()

        self.assertIn("workspaces", response_data)
        self.assertEqual(len(response_data["workspaces"]), 1)
        self.assertEqual(
            response_data["workspaces"][0]["id"],
            self.workspace.id,
        )

    def test_unauthenticated_session_cannot_get_workspaces(self):
        response = self.client.get("/api/workspaces/")

        self.assertEqual(response.status_code, 401)

    def test_authenticated_session_can_get_workspace_details(self):
        self.login_admin()

        response = self.client.get(
            f"/api/workspaces/{self.workspace.id}/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["id"], self.workspace.id)

    def test_post_without_csrf_token_is_rejected(self):
        self.login_admin()

        response = self.client.post(
            "/api/workspaces/",
            self.get_valid_create_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_post_with_valid_csrf_token_is_accepted(self):
        self.login_admin()

        csrf_response = self.client.get("/admin/login/")

        self.assertEqual(csrf_response.status_code, 200)
        self.assertIn("csrftoken", csrf_response.cookies)

        csrf_token = csrf_response.cookies["csrftoken"].value

        response = self.client.post(
            "/api/workspaces/",
            self.get_valid_create_data(),
            format="json",
            HTTP_X_CSRFTOKEN=csrf_token,
        )

        self.assertEqual(response.status_code, 201)

        created_workspace = Workspace.objects.get(
            id=response.json()["id"]
        )

        self.assertEqual(created_workspace.city, "Sopot")