from django.test import TestCase
from django.urls import reverse

from officing_web.owners.models import Owner
from officing_web.workspaces.models import Workspace


class WorkspaceDetailPageTests(TestCase):

    def setUp(self):
        self.owner = Owner.objects.create(name="Test Owner")

        self.workspace = Workspace.objects.create(
            city="Gdynia",
            street="Świętojańska",
            street_number="10",
            postal_code="81-001",
            daily_rate="150.00",
            deposit="300.00",
            owner=self.owner,
        )

    def test_workspace_detail_page_returns_200(self):
        response = self.client.get(
            reverse(
                "workspace-detail-page",
                kwargs={"workspace_id": self.workspace.id},
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_workspace_detail_page_uses_correct_template(self):
        response = self.client.get(
            reverse(
                "workspace-detail-page",
                kwargs={"workspace_id": self.workspace.id},
            )
        )

        self.assertTemplateUsed(
            response,
            "workspaces/detail.html",
        )

    def test_workspace_detail_page_contains_workspace_data(self):
        response = self.client.get(
            reverse(
                "workspace-detail-page",
                kwargs={"workspace_id": self.workspace.id},
            )
        )

        self.assertEqual(
            response.context["workspace"],
            self.workspace,
        )

    def test_nonexistent_workspace_returns_404(self):
        response = self.client.get(
            reverse(
                "workspace-detail-page",
                kwargs={"workspace_id": 99999},
            )
        )

        self.assertEqual(response.status_code, 404)