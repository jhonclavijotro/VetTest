"""
Script de población de datos sintéticos para VetTest.

Crea:
  - Usuario admin (admin / admin)
  - Dueños (owners)
  - Mascotas (pets)
  - Registros clínicos (clinical records)

Uso: uv run python seed_data.py
"""

import os
import sys
from datetime import date, timedelta
from random import choice, randint

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "vet_test.settings")
sys.path.insert(0, os.path.dirname(__file__))

django.setup()

from django.contrib.auth import get_user_model

from clinical_records.models import ClinicalRecord
from owners.models import Owner
from pets.models import Pet

User = get_user_model()


def create_admin():
    user, created = User.objects.get_or_create(
        username="admin",
        defaults={
            "email": "admin@vet.com",
            "is_staff": True,
            "is_superuser": True,
        },
    )
    if created:
        user.set_password("admin")
        user.save()
        print("  ✓ Usuario admin creado (admin / admin)")
    else:
        print("  - Usuario admin ya existe")
    return user


def create_owners():
    owners_data = [
        {
            "name": "María García Hernández",
            "phone": "555-1001",
            "email": "maria@email.com",
            "address": "Av. Principal 123, Colonia Centro",
        },
        {
            "name": "Carlos López Martínez",
            "phone": "555-1002",
            "email": "carlos@email.com",
            "address": "Calle Roble 456, Colonia del Valle",
        },
        {
            "name": "Ana Martínez Rodríguez",
            "phone": "555-1003",
            "email": "ana@email.com",
            "address": "Boulevard Reforma 789, Colonia Juárez",
        },
        {
            "name": "Pedro Ramírez Torres",
            "phone": "555-1004",
            "email": "pedro@email.com",
            "address": "Privada Olmos 321, Colonia Linda Vista",
        },
    ]

    owners = []
    for data in owners_data:
        owner, created = Owner.objects.get_or_create(
            name=data["name"],
            defaults=data,
        )
        owners.append(owner)

    print(f"  ✓ {len(owners)} dueños creados")
    return owners


def create_pets(owners):
    pets_data = [
        {"name": "Rex", "species": "dog", "breed": "Labrador Retriever", "age": 3, "weight": 28.5, "owner": owners[0]},
        {"name": "Luna", "species": "cat", "breed": "Siamés", "age": 2, "weight": 4.2, "owner": owners[0]},
        {"name": "Bobby", "species": "dog", "breed": "Beagle", "age": 5, "weight": 12.0, "owner": owners[1]},
        {"name": "Whiskers", "species": "cat", "breed": "Persa", "age": 4, "weight": 5.1, "owner": owners[1]},
        {"name": "Coco", "species": "bird", "breed": "Perico Australiano", "age": 1, "weight": 0.3, "owner": owners[1]},
        {"name": "Max", "species": "dog", "breed": "Pastor Alemán", "age": 6, "weight": 35.0, "owner": owners[2]},
        {"name": "Mimi", "species": "cat", "breed": "Angora", "age": 3, "weight": 3.8, "owner": owners[2]},
        {"name": "Toby", "species": "dog", "breed": "Bulldog Francés", "age": 1, "weight": 11.5, "owner": owners[3]},
        {"name": "Rocky", "species": "dog", "breed": "Golden Retriever", "age": 4, "weight": 30.2, "owner": owners[3]},
        {"name": "Pelusa", "species": "cat", "breed": "Mestizo", "age": 7, "weight": 4.0, "owner": owners[3]},
    ]

    pets = []
    for data in pets_data:
        pet, created = Pet.objects.get_or_create(
            name=data["name"],
            owner=data["owner"],
            defaults={k: v for k, v in data.items() if k != "owner"},
        )
        pets.append(pet)

    print(f"  ✓ {len(pets)} mascotas creadas")
    return pets


def create_clinical_records(pets):
    diagnoses = [
        "Vacunación antirrábica anual",
        "Infección de oído externo",
        "Control de peso y dieta",
        "Limpieza dental profunda",
        "Revisión general de rutina",
        "Dermatitis alérgica",
        "Infección urinaria",
        "Corte de uñas y revisión de almohadillas",
        "Desparasitación interna",
        "Control de pulgas y garrapatas",
        "Problema gastrointestinal",
        "Revisión post-operatoria",
        "Tratamiento para alergia estacional",
        "Extracción de sarro dental",
        "Vacunación múltiple (polivalente)",
    ]

    treatments = [
        "Antibiótico oral por 7 días. Reposo en casa.",
        "Aplicación de pipeta antipulgas. Regresar en 1 mes.",
        "Dieta hipocalórica recomendada. Ejercicio 30 min diarios.",
        "Antiinflamatorio recetado. Regresar en 15 días.",
        "Sin novedades. Próxima revisión en 6 meses.",
        "Shampoo medicado cada 3 días. Evitar alérgenos.",
        "Analgésico recetado. Regresar si hay fiebre.",
        "Probióticos por 10 días. Hidratación abundante.",
        "Desparasitante oral, dosis única. Repetir en 3 meses.",
        "Colirio antibiótico cada 8 horas por 5 días.",
    ]

    notes_options = [
        "El paciente respondió bien al tratamiento.",
        "Dueño reporta mejoría notable.",
        "Se recomienda seguimiento en 1 mes.",
        "Paciente con buen estado general.",
        "Signos vitales dentro de parámetros normales.",
        "Se explicaron cuidados al dueño.",
        "Pendiente de resultados de laboratorio.",
        "Requiere análisis de sangre adicional.",
    ]

    records = []
    today = date.today()

    for pet in pets:
        num_records = randint(1, 2)
        for i in range(num_records):
            record_date = today - timedelta(days=randint(1, 365))
            diagnosis = choice(diagnoses)
            treatment = choice(treatments) if randint(0, 1) else ""
            notes = choice(notes_options) if randint(0, 1) else ""
            record, created = ClinicalRecord.objects.get_or_create(
                pet=pet,
                date=record_date,
                diagnosis=diagnosis[:i] if i > 0 else diagnosis,
                defaults={
                    "treatment": treatment,
                    "notes": notes,
                },
            )
            if created:
                records.append(record)

    print(f"  ✓ {len(records)} registros clínicos creados")
    return records


def main():
    print("\n=== Poblando base de datos con datos sintéticos ===\n")

    print("1. Creando usuario administrador...")
    create_admin()

    print("2. Creando dueños...")
    owners = create_owners()

    print("3. Creando mascotas...")
    pets = create_pets(owners)

    print("4. Creando registros clínicos...")
    create_clinical_records(pets)

    print("\n=== Población completada exitosamente ===\n")
    print("Resumen:")
    print(f"  Usuarios:      {User.objects.count()}")
    print(f"  Dueños:        {Owner.objects.count()}")
    print(f"  Mascotas:      {Pet.objects.count()}")
    print(f"  Registros:     {ClinicalRecord.objects.count()}")

    print("\nCredenciales de administrador:")
    print("  Usuario: admin")
    print("  Contraseña: admin")
    print("  Admin URL:  http://localhost:8000/admin/")


if __name__ == "__main__":
    main()
