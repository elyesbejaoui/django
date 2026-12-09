from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView

from .models import Doctor, Patient, Specialty


@login_required
def home(request, name):
    return HttpResponse(f"hello {name}")


@login_required
def bonjour(request, classe):
    return HttpResponse(f"Bonjour {classe}")


@login_required
def listeSpecialites(request):
    specialites = Specialty.objects.all()
    return render(
        request,
        'accounts/liste.html',
        {'specialites': specialites},
    )


class DetailSpecialite(LoginRequiredMixin, DetailView):
    model = Specialty
    template_name = 'accounts/detail_specialite.html'
    context_object_name = 'specialite'
    queryset = Specialty.objects.prefetch_related('doctors')


class CreateSpecialite(LoginRequiredMixin, CreateView):
    model = Specialty
    fields = ('name',)
    template_name = 'accounts/specialite_form.html'
    success_url = reverse_lazy('listeSpecialites')


class ListMedecin(LoginRequiredMixin, ListView):
    model = Doctor
    template_name = 'AccountApp/list_medecins.html'
    context_object_name = 'medecins'
    queryset = Doctor.objects.prefetch_related('specialties')


class DetailMedecin(LoginRequiredMixin, DetailView):
    model = Doctor
    template_name = 'AccountApp/detail_medecin.html'
    context_object_name = 'medecin'
    queryset = Doctor.objects.prefetch_related(
        'specialties',
        'appointments__patient',
    )


class ListPatient(LoginRequiredMixin, ListView):
    model = Patient
    template_name = 'accounts/liste_patients.html'
    context_object_name = 'patients'
    queryset = Patient.objects.order_by('last_name', 'first_name')
