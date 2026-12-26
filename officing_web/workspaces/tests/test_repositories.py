from decimal import Decimal

from django.test import TestCase

from officing_web.owners.models import Owner
from officing_web.workspaces.models import Workspace
from officing_web.workspaces.repositories import DjangoWorkspaceRepository

class WorkspaceRepositoryTests(TestCase):

    def setUp(self):
        self.owner = Owner.objects.create(name="Hans Schmidt")
        self.repository = DjangoWorkspaceRepository()

        self.workspace1 = Workspace.objects.create(
            city="Gdynia",
            street="Świętojańska",
            street_number="54",
            postal_code="81-393",
            daily_rate=Decimal("200.00"),
            deposit=Decimal("50.00"),
            owner=self.owner,
        )

        self.workspace2 = Workspace.objects.create(
            city="Gdańsk",
            street="Długa",
            street_number="10",
            postal_code="80-827",
            daily_rate=Decimal("150.00"),
            deposit=Decimal("30.00"),
            owner=self.owner,
        )

        self.workspace3 = Workspace.objects.create(
            city="Sopot",
            street="Bohaterów Monte Cassino",
            street_number="20",
            postal_code="81-767",
            daily_rate=Decimal("180.00"),
            deposit=Decimal("40.00"),
            owner=self.owner,
        )

        self.deleted_workspace = Workspace.objects.create(
            city="Gdynia",
            street="Morska",
            street_number="100",
            postal_code="81-225",
            daily_rate=Decimal("120.00"),
            deposit=Decimal("20.00"),
            owner=self.owner,
            is_deleted=True,
        )

    def test_getall_returns_only_active(self):
        result = self.repository.get_all()

        self.assertEqual(len(result), 3)
        self.assertNotIn(self.deleted_workspace, result)

    def test_getall_returns_workspaces_sorted_by_id(self):
        result = self.repository.get_all()

        self.assertEqual(
            [workspace.id for workspace in result],
            sorted(workspace.id for workspace in result)
        )

    def test_getbyid_returns_active_workspace(self):
        result = self.repository.get_by_id(self.workspace1.id)

        self.assertEqual(result, self.workspace1)

    def test_getbyid_returns_none_for_nonexistent_workspace(self):
        result = self.repository.get_by_id(99999)

        self.assertIsNone(result)

    def test_getbyid_returns_none_for_deleted_workspace(self):
        result = self.repository.get_by_id(self.deleted_workspace.id)

        self.assertIsNone(result)

    def test_findbyaddress_ignores_letter_case(self):
        result = self.repository.find_by_address(
            city="gdynia",
            street="ŚWIĘTOJAŃSKA",
            street_number="54",
            postal_code="81-393",
        )

        self.assertEqual(result, self.workspace1)

    def test_findbyaddress_doesnt_return_deleted(self):
        result = self.repository.find_by_address(
            city="gdynia",
            street="morska",
            street_number="100",
            postal_code="81-225",
        )

        self.assertIsNone(result)

    def test_paginate_returns_correct_second_page(self):
        for number in range(22):
            Workspace.objects.create(
                city="Gdynia",
                street=f"Testowa {number}",
                street_number=str(number),
                postal_code="81-000",
                daily_rate=Decimal("100.00"),
                deposit=Decimal("0.00"),
                owner=self.owner,
            )

        result = self.repository.paginate(page=2, page_size=10)

        self.assertEqual(len(result.items), 10)
        self.assertEqual(result.page, 2)
        self.assertEqual(result.page_size, 10)
        self.assertEqual(result.total_items, 25)
        self.assertEqual(result.total_pages, 3)
        self.assertTrue(result.has_previous)
        self.assertTrue(result.has_next)

    def test_create_saves_workspace(self):
        data = {
            "city": "Gdynia",
            "street": "Władysława IV",
            "street_number": "12",
            "postal_code": "81-353",
            "daily_rate": Decimal("220.00"),
            "deposit": Decimal("50.00"),
            "owner": self.owner,
        }

        result = self.repository.create(data)

        self.assertIsNotNone(result.pk)
        self.assertTrue(Workspace.objects.filter(pk=result.pk).exists())

    def test_update_changes_active_workspace(self):
        result = self.repository.update(
            self.workspace1.id,
            {"daily_rate": Decimal("250.00")},
        )

        self.assertEqual(result.daily_rate, Decimal("250.00"))

    def test_update_returns_none_for_deleted_workspace(self):
        result = self.repository.update(
            self.deleted_workspace.id,
            {"daily_rate": Decimal("250.00")}
        )

        self.assertIsNone(result)

    def test_soft_delete_marks_workspace_as_deleted(self):
        result = self.repository.soft_delete(self.workspace1.id)

        self.assertTrue(result)
        self.workspace1.refresh_from_db()
        self.assertTrue(self.workspace1.is_deleted)

    def test_soft_delete_returns_false_for_nonexistent_workspace(self):
        result = self.repository.soft_delete(999999)

        self.assertFalse(result)