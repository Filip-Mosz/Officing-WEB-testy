from decimal import Decimal

from django.conf import settings
from django.test import TestCase
from django.test import override_settings
from django.contrib.auth.models import User, Group
from rest_framework.test import APIClient

from officing_web.owners.models import Owner
from officing_web.workspaces.models import Workspace

class WorkspaceAPITests(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.admin_group, _ = Group.objects.get_or_create(name="Admin")
        self.moderator_group, _ = Group.objects.get_or_create(name="Moderator")
        self.user_group, _ = Group.objects.get_or_create(name="User")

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

        #if not specified test are performed as User.
        self.client.force_login(self.user)

        self.owner = Owner.objects.create(name="Tove Jansson")

        self.workspace1 = Workspace.objects.create(
            city="Gdynia",
            street="Świętojańska",
            street_number="10",
            postal_code="81-391",
            daily_rate=Decimal("100.00"),
            deposit=Decimal("20.00"),
            is_available=True,
            owner=self.owner,
        )

        self.workspace2 = Workspace.objects.create(
            city="Gdynia",
            street="Władysława IV",
            street_number="20",
            postal_code="81-353",
            daily_rate=Decimal("150.00"),
            deposit=Decimal("10.00"),
            is_available=True,
            owner=self.owner,
        )

        self.workspace3 = Workspace.objects.create(
            city="Sopot",
            street="Bohaterów Monte Cassino",
            street_number="5",
            postal_code="81-767",
            daily_rate=Decimal("200.00"),
            deposit=Decimal("300.00"),
            is_available=True,
            owner=self.owner,
        )

        self.deleted_workspace = Workspace.objects.create(
            city="Gdańsk",
            street="Długa",
            street_number="1",
            postal_code="80-827",
            daily_rate=Decimal("250.00"),
            deposit=Decimal("100.00"),
            is_available=True,
            owner=self.owner,
            is_deleted=True,
        )

#get
    def test_get_workspaces_returns_active_workspaces(self):
        response = self.client.get("/api/workspaces/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["workspaces"]),3)

    def test_get_workspaces_does_not_return_deleted_workspaces(self):
        response = self.client.get("/api/workspaces/")

        ids = [
            workspace["id"]
            for workspace in response.data["workspaces"]
        ]

        self.assertNotIn(self.deleted_workspace.id, ids)

    def test_get_workspaces_returns_pagination_metadata(self):
        response = self.client.get("/api/workspaces/")

        self.assertEqual(response.data["page"], 1)
        self.assertEqual(response.data["page_size"], 10)
        self.assertEqual(response.data["total_results"], 3)
        self.assertFalse(response.data["has_next"])

    def test_get_workspaces_supports_page_size(self):
        response = self.client.get(
            "/api/workspaces/?page=1&page_size=2"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["workspaces"]), 2)
        self.assertTrue(response.data["has_next"])

    def test_get_workspaces_rejects_invalid_page(self):
        response = self.client.get("/api/workspaces/?page=0")

        self.assertEqual(response.status_code, 400)

    def test_get_workspaces_rejects_invalid_page_size(self):
        response = self.client.get(
            "/api/workspaces/?page_size=101"
        )

        self.assertEqual(response.status_code, 400)

    def test_get_empty_workspaces_list(self):
        Workspace.objects.update(is_deleted=True)

        response = self.client.get("/api/workspaces/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["workspaces"], [])
        self.assertEqual(response.data["total_results"], 0)

    def test_get_workspace_details(self):
        response = self.client.get(
            f"/api/workspaces/{self.workspace1.id}/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["id"], self.workspace1.id)
        self.assertEqual(response.data["daily_rate"],"100.00",)

    def test_get_nonexistent_workspace_returns_404(self):
        response = self.client.get("/api/workspaces/99999/")

        self.assertEqual(response.status_code, 404)

    def test_get_deleted_workspace_returns_404(self):
        response = self.client.get( f"/api/workspaces/{self.deleted_workspace.id}/")

        self.assertEqual(response.status_code, 404)

#post
    def get_valid_create_data(self):
        return {
            "city":"Naantali",
            "street":"Kaivokatu",
            "street_number":"5",
            "postal_code":"21-100",
            "daily_rate": "120.00",
            "deposit": "20.00",
            "owner_id": self.owner.id,
        }

    def test_admin_can_create_workspace(self):
        self.client.force_login(self.admin)

        response = self.client.post(
            "/api/workspaces/",
            self.get_valid_create_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertIn("id", response.data)

    def test_created_workspace_has_default_values(self):
        self.client.force_login(self.admin)

        data = self.get_valid_create_data()
        data.pop("deposit")

        response = self.client.post(
            "/api/workspaces/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        workspace = Workspace.objects.get(id=response.data["id"])

        self.assertEqual(workspace.deposit, Decimal("0.00"))
        self.assertTrue(workspace.is_available)

    def test_user_cannot_create_workspace(self):
        response = self.client.post(
            "/api/workspaces/",
            self.get_valid_create_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_moderator_can_create_workspace(self):
        self.client.force_login(self.moderator)

        response = self.client.post(
            "/api/workspaces/",
            self.get_valid_create_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 201)

    def test_missing_role_cannot_create_workspace(self):
        response = self.client.post(
            "/api/workspaces/",
            self.get_valid_create_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_invalid_postal_code_returns_400(self):
        self.client.force_login(self.admin)
        data = self.get_valid_create_data()
        data["postal_code"] = "12345"

        response = self.client.post(
            "/api/workspaces/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_missing_city_returns_400(self):
        self.client.force_login(self.admin)
        data = self.get_valid_create_data()
        del data["city"]

        response = self.client.post(
            "/api/workspaces/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_zero_daily_rate_returns_400(self):
        self.client.force_login(self.admin)
        data = self.get_valid_create_data()
        data["daily_rate"] = "0.00"

        response = self.client.post(
            "/api/workspaces/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_negative_deposit_returns_400(self):
        self.client.force_login(self.admin)
        data = self.get_valid_create_data()
        data["deposit"] = "-10.00"

        response = self.client.post(
            "/api/workspaces/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_nonexistent_owner_returns_400(self):
        self.client.force_login(self.admin)
        data = self.get_valid_create_data()
        data["owner_id"] = 99999

        response = self.client.post(
            "/api/workspaces/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)

#patch

    def test_admin_can_update_workspace(self):
        self.client.force_login(self.admin)

        response = self.client.patch(
            f"/api/workspaces/{self.workspace1.id}/",
            {
                "daily_rate": "180.00",
                "is_available": False,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        self.workspace1.refresh_from_db()

        self.assertEqual(
            self.workspace1.daily_rate,
            Decimal("180.00"),
        )
        self.assertFalse(self.workspace1.is_available)

    def test_moderator_can_update_workspace(self):
        self.client.force_login(self.moderator)

        response = self.client.patch(
            f"/api/workspaces/{self.workspace1.id}/",
            {
                "daily_rate": "180.00",
                "is_available": True,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)

    def test_user_cannot_update_workspace(self):
        response = self.client.patch(
            f"/api/workspaces/{self.workspace1.id}/?role=admin",
            {
                "daily_rate": "180.00",
                "is_available": True,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_missing_daily_rate_returns_400(self):
        self.client.force_login(self.admin)
        response = self.client.patch(
            f"/api/workspaces/{self.workspace1.id}/",
            {
                "is_available": False,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_missing_is_available_returns_400(self):
        self.client.force_login(self.admin)
        response = self.client.patch(
            f"/api/workspaces/{self.workspace1.id}/",
            {
                "daily_rate": "180.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_zero_daily_rate_returns_400_on_update(self):
        self.client.force_login(self.admin)
        response = self.client.patch(
            f"/api/workspaces/{self.workspace1.id}/",
            {
                "daily_rate": "0.00",
                "is_available": True,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_update_nonexistent_workspace_returns_404(self):
        self.client.force_login(self.admin)
        response = self.client.patch(
            "/api/workspaces/99999/",
            {
                "daily_rate": "180.00",
                "is_available": True,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 404)

    def test_update_deleted_workspace_returns_404(self):
        self.client.force_login(self.admin)
        response = self.client.patch(
            f"/api/workspaces/{self.deleted_workspace.id}/",
            {
                "daily_rate": "180.00",
                "is_available": True,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 404)

#delete, but softly
    def test_admin_can_delete_workspace(self):
        self.client.force_login(self.admin)

        response = self.client.delete( f"/api/workspaces/{self.workspace1.id}/")

        self.assertEqual(response.status_code, 204)

        self.workspace1.refresh_from_db()

        self.assertTrue(self.workspace1.is_deleted)

    def test_moderator_cant_delete_workspace(self):
        self.client.force_login(self.moderator)

        response = self.client.delete(f"/api/workspaces/{self.workspace1.id}/")

        self.assertEqual(response.status_code, 403)

        self.workspace1.refresh_from_db()
        self.assertFalse(self.workspace1.is_deleted)

    def test_user_cannot_delete_workspace(self):
        response = self.client.delete(f"/api/workspaces/{self.workspace1.id}/")

        self.assertEqual(response.status_code, 403)

    def test_delete_unavailable_workspace_returns_409(self):
        self.client.force_login(self.admin)
        self.workspace1.is_available = False
        self.workspace1.save()

        response = self.client.delete(f"/api/workspaces/{self.workspace1.id}/")

        self.assertEqual(response.status_code, 409)

    def test_delete_nonexistent_workspace_returns_404(self):
        self.client.force_login(self.admin)
        response = self.client.delete("/api/workspaces/99999/")

        self.assertEqual(response.status_code, 404)

    def test_deleted_workspace_is_not_physically_removed(self):
        self.client.force_login(self.admin)
        workspace_id = self.workspace1.id

        self.client.delete(f"/api/workspaces/{workspace_id}/")

        self.assertTrue(Workspace.objects.filter(id=workspace_id).exists())

    def test_get_workspace_details_returns_owner(self):
        response = self.client.get(
            f"/api/workspaces/{self.workspace1.id}/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("owner", response.data)
        self.assertEqual(
            response.data["owner"],
            {
                "id": self.owner.id,
                "name": "Tove Jansson",
            },
        )

    def test_get_workspaces_returns_owner(self):
        response = self.client.get("/api/workspaces/")

        self.assertEqual(response.status_code, 200)

        workspace_data = response.data["workspaces"][0]

        self.assertIn("owner", workspace_data)
        self.assertEqual(
            workspace_data["owner"]["id"],
            self.owner.id,
        )
        self.assertEqual(
            workspace_data["owner"]["name"],
            "Tove Jansson",
        )
