from dataclasses import dataclass
from typing import Protocol

from django.core.exceptions import ValidationError
from django.core.paginator import Paginator

from officing_web.workspaces.models import Workspace
from officing_web.owners.models import Owner


@dataclass
class PageResult:
    items: list
    page: int
    page_size: int
    total_items: int
    total_pages: int
    has_next: bool
    has_previous: bool

class WorkspaceRepository(Protocol):
    def get_all(self) -> list:
        ...

    def get_by_id(self, workspace_id: int):
        ...

    def find_by_address(
            self,
            city: str,
            street: str,
            street_number: str,
            postal_code: str,
            ):
        ...

    def create(self, data: dict):
        ...

    def update(self, workspace: Workspace, data: dict):
        ...

    def soft_delete(self, workspace_id: int) -> bool:
        ...

    def paginate(self, page: int, page_size: int) -> PageResult:
        ...

    def get_owner_by_id(self, owner_id: int):
        ...

class DjangoWorkspaceRepository:

    EDITABLE_FIELDS = {
        "city",
        "street",
        "street_number",
        "postal_code",
        "daily_rate",
        "deposit",
        "is_available",
        "owner",
    }

    def get_all(self) -> list:
        return list(
            Workspace.objects
            .filter(is_deleted=False)
            .select_related("owner")
            .order_by("id")
        )

    def get_by_id(self, workspace_id: int):
        return (
            Workspace.objects
            .select_related('owner')
            .filter(id=workspace_id, is_deleted=False)
            .first()
        )

    def find_by_address(self, city: str, street: str, street_number: str, postal_code: str):
        def normalize(value):
            return value.casefold()

        for workspace in self.get_all():
            if (
                    normalize(workspace.city) == normalize(city)
                    and normalize(workspace.street) == normalize(street)
                    and normalize(workspace.street_number)
                    == normalize(street_number)
                    and normalize(workspace.postal_code)
                    == normalize(postal_code)
            ):
                return workspace

        return None

    def create(self, data: dict):
        workspace = Workspace(**data)
        workspace.is_deleted = False
        workspace.full_clean()
        workspace.save()
        return workspace

    def update(self, workspace: Workspace, data: dict):

        if workspace.pk is None or workspace.is_deleted:
            return None

        invalid_fields = set(data.keys()) - self.EDITABLE_FIELDS

        if invalid_fields:
            raise ValidationError(
                f"Fields cannot be updated: {invalid_fields}"
            )

        if not data:
            return workspace

        for field, value in data.items():
            setattr(workspace, field, value)

        workspace.full_clean()
        workspace.save(update_fields=list(data.keys()))

        return workspace

    def soft_delete(self, workspace_id: int) -> bool:
        updated_count = (
            Workspace.objects
            .filter(id = workspace_id, is_deleted=False).update(is_deleted=True)
        )

        return updated_count > 0

    def paginate(self, page: int, page_size: int) -> PageResult:
        if page_size <= 0:
            raise ValueError("page_size must be greater than 0")

        queryset = (
            Workspace.objects
            .filter(is_deleted=False)
            .select_related("owner")
            .order_by("id")
        )

        paginator = Paginator(queryset, page_size)
        page_object = paginator.get_page(page)

        return PageResult(
            items=list(page_object.object_list),
            page=page_object.number,
            page_size=page_size,
            total_items=paginator.count,
            total_pages=paginator.num_pages,
            has_next=page_object.has_next(),
            has_previous=page_object.has_previous(),
        )

    def get_owner_by_id(self, owner_id: int):
        return Owner.objects.filter(id=owner_id).first()