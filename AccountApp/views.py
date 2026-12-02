from django.http import HttpResponse
from django.shortcuts import render
from django.views.generic import DetailView, ListView

from .models import Doctor, Patient, Specialty


def home(request, name):
    return HttpResponse(f"hello {name}")


def bonjour(request, classe):
    return HttpResponse(f"Bonjour {classe}")


def listeSpecialites(request):
    specialites = Specialty.objects.all()
    return render(
        request,
        'accounts/liste.html',
        {'specialites': specialites},
    )


class ListMedecin(ListView):
    model = Doctor
    template_name = 'AccountApp/list_medecins.html'
    context_object_name = 'medecins'
    queryset = Doctor.objects.prefetch_related('specialties')


class DetailMedecin(DetailView):
    model = Doctor
    template_name = 'AccountApp/detail_medecin.html'
    context_object_name = 'medecin'
    queryset = Doctor.objects.prefetch_related(
        'specialties',
        'appointments__patient',
    )


class ListPatient(ListView):
    model = Patient
    template_name = 'AccountApp/list_patients.html'
    context_object_name = 'patients'
    queryset = Patient.objects.order_by('last_name', 'first_name')
