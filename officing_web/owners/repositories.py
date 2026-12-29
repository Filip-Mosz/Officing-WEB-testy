from django.core.exceptions import ValidationError

from officing_web.owners.models import Owner

class DjangoOwnerRepository:

    def get_all(self) -> list:
        return list(Owner.objects.all().order_by('id'))

    def get_by_id(self, owner_id: int):
        return Owner.objects.filter(id=owner_id).first()    
    
    def create(self, data: dict):
        owner = Owner(**data)
        owner.full_clean()
        owner.save()
        return owner


    EDITABLE_FIELDS = {
        "name",
    }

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
