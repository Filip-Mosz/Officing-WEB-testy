from math import ceil

from officing_web.workspaces.models import Workspace
from officing_web.workspaces.repositories import PageResult
from officing_web.owners.models import Owner


class FakeWorkspaceRepository:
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

    def __init__(self, workspaces=None):
        self.workspaces = list(workspaces or [])
        self.next_id = 1

        for workspace in self.workspaces:
            if workspace.pk is not None:
                self.next_id = max(
                    self.next_id,
                    workspace.pk + 1
                )

    def get_all(self) -> list:
        return sorted(
            [
                workspace
                for workspace in self.workspaces
                if not workspace.is_deleted
            ],
            key=lambda workspace: workspace.id
        )

    def get_by_id(self, workspace_id: int):
        for workspace in self.workspaces:
            if (
                workspace.id == workspace_id
                and not workspace.is_deleted
            ):
                return workspace

        return None

    def find_by_address(
            self,
            city: str,
            street: str,
            street_number: str,
            postal_code: str,
                        ):
        for workspace in self.get_all():
            if (
                workspace.city.casefold() == city.casefold()
                and workspace.street.casefold() == street.casefold()
                and workspace.street_number.casefold() == street_number.casefold()
                and workspace.postal_code.casefold() == postal_code.casefold()
            ):
                return workspace

        return None

    def create(self, data: dict):
        workspace = Workspace(**data)
        workspace.is_deleted = False
        workspace.pk = self.next_id

        self.next_id += 1
        self.workspaces.append(workspace)

        return workspace

    def update(self, workspace: Workspace, data: dict):

        if workspace not in self.workspaces or workspace.is_deleted:
            return None

        invalid_fields = (
            set(data.keys()) - FakeWorkspaceRepository.EDITABLE_FIELDS
        )

        if invalid_fields:
            raise ValueError(f"Fields cannot be updated: {invalid_fields}")

        for field, value in data.items():
            setattr(workspace, field, value)

        return workspace

    def soft_delete(self, workspace_id: int) -> bool:
        workspace = self.get_by_id(workspace_id)

        if workspace is None:
            return False

        workspace.is_deleted = True
        return True

    def paginate(self, page: int, page_size: int) -> PageResult:
        if page_size <= 0:
            raise ValueError("page_size must be grater than 0")

        workspaces = self.get_all()
        total_items = len(workspaces)
        total_pages = ceil(total_items / page_size)

        page = max(1, min(page, total_pages))

        start = (page - 1) * page_size
        end = start + page_size

        return PageResult(
            items=workspaces[start:end],
            page=page,
            page_size=page_size,
            total_items=total_items,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_previous=page > 1,
        )

    def get_owner_by_id(self, owner_id: int):
        for workspace in self.workspaces:
            if workspace.owner.id == owner_id:
                return workspace.owner

        return None