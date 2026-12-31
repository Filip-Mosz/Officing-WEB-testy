
from typing import Protocol

from django.core.exceptions import ValidationError

from officing_web.owners.models import Owner


class OwnerRepository(Protocol):

    def get_all(self) -> list:
        ...

    def get_by_id(self, owner_id: int):
        ...

    def create(self, data: dict):
        ...

    def update(self, owner: Owner, data: dict):
        ...

    def delete(self, owner_id: int) -> bool:
        ...


class DjangoOwnerRepository:

    EDITABLE_FIELDS = {
        "name",
    }

    def get_all(self) -> list:
        return list(
            Owner.objects.all().order_by("id")
        )

    def get_by_id(self, owner_id: int):
        return Owner.objects.filter(
            id=owner_id
        ).first()

    def create(self, data: dict):
        owner = Owner(**data)
        owner.full_clean()
        owner.save()
        return owner

    def update(self, owner: Owner, data: dict):
        if owner.pk is None:
            return None

        invalid_fields = set(data.keys()) - self.EDITABLE_FIELDS

        if invalid_fields:
            raise ValidationError(
                f"Fields cannot be updated: {invalid_fields}"
            )

        if not data:
            return owner

        for field, value in data.items():
            setattr(owner, field, value)

        owner.full_clean()
        owner.save(update_fields=list(data.keys()))

        return owner

    def delete(self, owner_id: int) -> bool:
        owner = self.get_by_id(owner_id)

        if owner is None:
            return False

        owner.delete()
        return True
