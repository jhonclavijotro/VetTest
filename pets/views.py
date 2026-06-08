from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from clinical_records.forms import ClinicalRecordForm
from clinical_records.models import ClinicalRecord

from .forms import PetForm
from .models import Pet


class CustomLoginView(LoginView):
    template_name = "registration/login.html"


@login_required
def dashboard(request):
    total_pets = Pet.objects.count()
    total_owners = Pet.objects.values("owner").distinct().count()
    recent_records = ClinicalRecord.objects.select_related("pet__owner").order_by("-date")[:10]
    return render(
        request,
        "dashboard.html",
        {
            "total_pets": total_pets,
            "total_owners": total_owners,
            "recent_records": recent_records,
        },
    )


@login_required
def pet_list(request):
    query = request.GET.get("q", "")
    pets = Pet.objects.select_related("owner").all()
    if query:
        pets = pets.filter(Q(name__icontains=query) | Q(species__icontains=query) | Q(breed__icontains=query))
    return render(request, "pets/pet_list.html", {"pets": pets, "query": query})


@login_required
def pet_create(request):
    if request.method == "POST":
        form = PetForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("pet_list")
    else:
        form = PetForm()
    return render(request, "pets/pet_form.html", {"form": form, "title": "Nueva Mascota"})


@login_required
def pet_update(request, pk):
    pet = get_object_or_404(Pet, pk=pk)
    if request.method == "POST":
        form = PetForm(request.POST, request.FILES, instance=pet)
        if form.is_valid():
            form.save()
            return redirect("pet_list")
    else:
        form = PetForm(instance=pet)
    return render(request, "pets/pet_form.html", {"form": form, "title": "Editar Mascota"})


@login_required
def pet_delete(request, pk):
    pet = get_object_or_404(Pet, pk=pk)
    if request.method == "POST":
        pet.delete()
        return redirect("pet_list")
    return render(request, "pets/pet_confirm_delete.html", {"pet": pet})


@login_required
def pet_detail(request, pk):
    pet = get_object_or_404(Pet.objects.select_related("owner"), pk=pk)
    records = ClinicalRecord.objects.filter(pet=pet)
    form = ClinicalRecordForm()
    return render(
        request,
        "pets/pet_detail.html",
        {
            "pet": pet,
            "records": records,
            "form": form,
        },
    )


@login_required
def add_record(request, pet_pk):
    pet = get_object_or_404(Pet, pk=pet_pk)
    if request.method == "POST":
        form = ClinicalRecordForm(request.POST, request.FILES)
        if form.is_valid():
            record = form.save(commit=False)
            record.pet = pet
            record.save()
    return redirect("pet_detail", pk=pet_pk)
