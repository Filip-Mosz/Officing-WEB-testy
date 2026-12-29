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
