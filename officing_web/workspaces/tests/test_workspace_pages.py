from django.test import TestCase
from django.urls import reverse


class WorkspacePageTests(TestCase):

    def test_workspace_list_page_returns_200(self):
        response = self.client.get(
            reverse("workspace-list-page")
        )

        self.assertEqual(response.status_code, 200)

    def test_workspace_list_page_uses_correct_template(self):
        response = self.client.get(
            reverse("workspace-list-page")
        )

        self.assertTemplateUsed(
            response,
            "workspaces/list.html",
        )

    def test_workspace_details_page_returns_200(self):
        response = self.client.get(
            reverse(
                "workspace-details-page",
                kwargs={"workspace_id": 10},
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_workspace_details_page_uses_correct_template(self):
        response = self.client.get(
            reverse(
                "workspace-details-page",
                kwargs={"workspace_id": 10},
            )
        )

        self.assertTemplateUsed(
            response,
            "workspaces/details.html",
        )

    def test_workspace_details_page_passes_workspace_id(self):
        response = self.client.get(
            reverse(
                "workspace-details-page",
                kwargs={"workspace_id": 10},
            )
        )

        self.assertEqual(
            response.context["workspace_id"],
            10,
        )