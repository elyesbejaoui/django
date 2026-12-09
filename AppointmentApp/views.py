from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from AccountApp.models import Patient

from .forms import AppointmentForm
from .models import Appointment


class AppointmentListView(LoginRequiredMixin, ListView):
    model = Appointment
    template_name = 'AppointmentApp/list_rdv.html'
    context_object_name = 'rendez_vous'
    queryset = Appointment.objects.select_related('doctor', 'patient')


class AppointmentDetailView(LoginRequiredMixin, DetailView):
    model = Appointment
    template_name = 'AppointmentApp/detail_rdv.html'
    context_object_name = 'rdv'
    queryset = Appointment.objects.select_related('doctor', 'patient')


@login_required
def liste_rdv_par_statut(request, status):
    status_map = {
        'en-attente': Appointment.Status.PENDING,
        'confirme': Appointment.Status.CONFIRMED,
        'annule': Appointment.Status.CANCELLED,
    }
    try:
        appointment_status = status_map[status]
    except KeyError as exc:
        raise Http404("Statut de rendez-vous inconnu.") from exc

    rendez_vous = Appointment.objects.filter(
        status=appointment_status
    ).select_related('doctor', 'patient')
    return render(
        request,
        'AppointmentApp/list_rdv.html',
        {'rendez_vous': rendez_vous, 'status': status},
    )


class MesRdv(LoginRequiredMixin, ListView):
    model = Appointment
    template_name = 'accounts/RendezVousByPatient.html'
    context_object_name = 'rendez_vous'

    def get_queryset(self):
        self.patient = get_object_or_404(Patient, pk=self.kwargs['patient_id'])
        return Appointment.objects.filter(
            patient=self.patient
        ).select_related('doctor').order_by('-appointment_date')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patient'] = self.patient
        return context


class DetailRdv(LoginRequiredMixin, DetailView):
    model = Appointment
    template_name = 'AppointmentApp/detail_rdv.html'
    context_object_name = 'rdv'
    pk_url_kwarg = 'rdv_id'

    def get_queryset(self):
        return Appointment.objects.filter(
            patient_id=self.kwargs['patient_id']
        ).select_related('doctor', 'patient')


class UpdateRdv(LoginRequiredMixin, UpdateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = 'accounts/rdv_patient_form.html'
    context_object_name = 'rdv'
    pk_url_kwarg = 'rdv_id'

    def get_queryset(self):
        return Appointment.objects.filter(
            patient_id=self.kwargs['patient_id'],
            status=Appointment.Status.PENDING,
        )

    def get_success_url(self):
        return reverse('mes_rdv', kwargs={'patient_id': self.kwargs['patient_id']})


class DeleteRdv(LoginRequiredMixin, DeleteView):
    model = Appointment
    template_name = 'accounts/confirm_rdv.html'
    context_object_name = 'rdv'
    pk_url_kwarg = 'rdv_id'
    success_url = reverse_lazy('liste_patients')

    def get_queryset(self):
        return Appointment.objects.filter(
            patient_id=self.kwargs['patient_id']
        )

    def get_success_url(self):
        return reverse('mes_rdv', kwargs={'patient_id': self.object.patient_id})


class PrendreRdv(LoginRequiredMixin, CreateView):
    model = Appointment
    fields = ('doctor', 'appointment_date', 'reason')
    template_name = 'accounts/rdv_patient_form.html'

    def form_valid(self, form):
        form.instance.patient = get_object_or_404(
            Patient,
            pk=self.kwargs['patient_id'],
        )
        form.instance.status = Appointment.Status.PENDING
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('mes_rdv', kwargs={'patient_id': self.kwargs['patient_id']})


@login_required
@require_POST
def annuler_rdv(request, patient_id, rdv_id):
    get_object_or_404(Patient, pk=patient_id)
    rdv = get_object_or_404(
        Appointment,
        pk=rdv_id,
        patient_id=patient_id,
        status=Appointment.Status.PENDING,
    )
    rdv.status = Appointment.Status.CANCELLED
    rdv.updated_at = timezone.now()
    rdv.save(update_fields=('status', 'updated_at'))
    return redirect('mes_rdv', patient_id=patient_id)
