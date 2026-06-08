from datetime import date
from typing import List, Optional

from django.db import close_old_connections
from django.db.models.fields.files import FieldFile
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, field_validator

router = APIRouter()


class OwnerOut(BaseModel):
    id: int
    name: str
    phone: str
    email: str
    address: str

    class Config:
        from_attributes = True


class PetOut(BaseModel):
    id: int
    name: str
    species: str
    breed: str
    age: Optional[int] = None
    weight: Optional[float] = None
    photo: Optional[str] = None
    owner_id: int

    class Config:
        from_attributes = True

    @field_validator("photo", mode="before")
    @classmethod
    def coerce_photo(cls, v):
        if isinstance(v, FieldFile) and v:
            return v.url
        return None


class PetCreate(BaseModel):
    name: str
    species: str
    breed: str = ""
    age: Optional[int] = None
    weight: Optional[float] = None
    owner_id: int


class ClinicalRecordOut(BaseModel):
    id: int
    pet_id: int
    date: date
    diagnosis: str
    treatment: str
    notes: str
    pdf_attachment: Optional[str] = None

    class Config:
        from_attributes = True

    @field_validator("pdf_attachment", mode="before")
    @classmethod
    def coerce_pdf(cls, v):
        if isinstance(v, FieldFile) and v:
            return v.url
        return None


@router.get("/pets/", response_model=List[PetOut])
def list_pets():
    close_old_connections()
    from pets.models import Pet

    return list(Pet.objects.select_related("owner").all())


@router.post("/pets/", response_model=PetOut, status_code=201)
def create_pet(data: PetCreate):
    close_old_connections()
    from owners.models import Owner
    from pets.models import Pet

    try:
        owner = Owner.objects.get(id=data.owner_id)
    except Owner.DoesNotExist:
        raise HTTPException(status_code=404, detail="Owner not found")
    pet = Pet.objects.create(
        name=data.name,
        species=data.species,
        breed=data.breed,
        age=data.age,
        weight=data.weight,
        owner=owner,
    )
    return pet


@router.get("/pets/{pet_id}/records/", response_model=List[ClinicalRecordOut])
def list_records(pet_id: int):
    close_old_connections()
    from clinical_records.models import ClinicalRecord
    from pets.models import Pet

    try:
        Pet.objects.get(id=pet_id)
    except Pet.DoesNotExist:
        raise HTTPException(status_code=404, detail="Pet not found")
    return list(ClinicalRecord.objects.filter(pet_id=pet_id))


@router.post("/pets/{pet_id}/records/", response_model=ClinicalRecordOut, status_code=201)
async def create_record(
    pet_id: int,
    diagnosis: str = Form(...),
    treatment: str = Form(""),
    notes: str = Form(""),
    pdf: UploadFile = File(None),
):
    close_old_connections()
    from clinical_records.models import ClinicalRecord
    from pets.models import Pet

    try:
        Pet.objects.get(id=pet_id)
    except Pet.DoesNotExist:
        raise HTTPException(status_code=404, detail="Pet not found")

    record = ClinicalRecord(pet_id=pet_id, diagnosis=diagnosis, treatment=treatment, notes=notes)
    if pdf:
        record.pdf_attachment = pdf
    record.save()
    return record
