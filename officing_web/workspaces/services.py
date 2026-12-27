from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from officing_web.workspaces.exceptions import (
    WorkspaceAlreadyExistsError,
    WorkspaceNotFoundError,
    WorkspacePermissionError,
    WorkspaceUnavailableError,
    WorkspaceValidationError,
)
from officing_web.workspaces.permissions import UserRole

class WorkspaceService:

    CREATE_ROLES = {
        UserRole.ADMIN,
    }

    WRITE_ROLES = {
        UserRole.ADMIN,
        UserRole.MODERATOR,
    }

    def __init__(self, repository):
        self.repository = repository

    def _check_create_permission(self, user_role):
        if user_role not in self.CREATE_ROLES:
            raise WorkspacePermissionError("You do not have permission to create workspaces.")

    def _check_write_permission(self, user_role):
        if user_role not in self.WRITE_ROLES:
            raise WorkspacePermissionError("You do not have permission to modify workspaces.")

    def create_workspace(self, data, user_role):
        self._check_create_permission(user_role)

        data=dict(data)

        if "is_deleted" in data:
            raise WorkspaceValidationError("Cannot create deleted workspace.")

        owner = data.pop("owner", None)
        owner_id = data.pop("owner_id", None)

        if owner is None:
            if owner_id is None:
                raise WorkspaceValidationError("Owner is required.")

            owner = self.repository.get_owner_by_id(owner_id)

        if owner is None:
            raise WorkspaceValidationError("Owner does not exist.")

        data["owner"] = owner

        required_fields = {
            "city",
            "street",
            "street_number",
            "postal_code",
            "daily_rate",
            "deposit",
            "owner",
        }

        if not required_fields.issubset(data):
            raise WorkspaceValidationError("Missing required workspace fields.")

        existing = self.repository.find_by_address(
            city=data["city"],
            street=data["street"],
            street_number=data["street_number"],
            postal_code=data["postal_code"],
        )

        if existing is not None:
            raise WorkspaceAlreadyExistsError("Workspace with this address already exists.")

        data.setdefault("is_available", True)

        try:
            with transaction.atomic():
                return self.repository.create(data)
        except ValidationError as err:
            raise WorkspaceValidationError(str(err)) from err
        except IntegrityError as err:
            raise WorkspaceValidationError(
           "Workspace cannot be created because of a database constraint"
           ) from err

    def get_paginated_workspaces(self, page, page_size):
        return self.repository.paginate(page, page_size)

    def get_workspaces(self):
        return self.repository.get_all()

    def get_workspace(self, workspace_id):
        workspace = self.repository.get_by_id(workspace_id)

        if workspace is None:
            raise WorkspaceNotFoundError(f"Workspace with id {workspace_id} not found.")

        return workspace

    def update_workspace(self, workspace_id, data, user_role):
        self._check_write_permission(user_role)

        workspace = self.repository.get_by_id(workspace_id)

        if workspace is None:
            raise WorkspaceNotFoundError(f"Workspace with id {workspace_id} not found.")

        data= dict(data)

        forbidden_fields = {
            "id",
            "pk",
            "owner",
            "is_deleted",
        }

        if forbidden_fields.intersection(data):
            raise WorkspaceValidationError("You tried to update field(s), that cannot be updated.")

        existing = self.repository.find_by_address(
            city=data.get("city", workspace.city),
            street=data.get("street", workspace.street),
            street_number=data.get(
                "street_number", workspace.street_number
            ),
            postal_code=data.get("postal_code", workspace.postal_code),
        )

        if existing is not None and existing.id != workspace.id:
            raise WorkspaceAlreadyExistsError("Workspace with this address already exists.")

        try:
            with transaction.atomic():
                updated = self.repository.update(workspace, data)

                if updated is None:
                    raise WorkspaceNotFoundError(f"Workspace with ID {workspace_id} was not found.")

                return updated
        except ValidationError as err:
            raise WorkspaceValidationError(str(err)) from err

    def delete_workspace(self, workspace_id, user_role):
        self._check_write_permission(user_role)

        workspace = self.repository.get_by_id(workspace_id)

        if workspace is None:
            raise WorkspaceNotFoundError(f"Workspace with id {workspace_id} not found.")

        if not workspace.is_available:
            raise WorkspaceUnavailableError("Unavailable Workspace cannot be deleted.")

        with transaction.atomic():
            deleted = self.repository.soft_delete(workspace_id)

        if not deleted:
            raise WorkspaceNotFoundError(
                f"Workspace with ID {workspace_id} was not found."
            )

        return True