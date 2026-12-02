from datetime import timedelta

from django.contrib import admin
from django.utils import timezone

from .models import Appointment


class AppointmentInline(admin.StackedInline):
    model = Appointment
    extra = 0
    readonly_fields = ('created_at', 'updated_at')


class DateRangeFilter(admin.SimpleListFilter):
    title = 'Date du rendez-vous'
    parameter_name = 'date'

    def lookups(self, request, model_admin):
        return (
            ('today', "Aujourd'hui"),
            ('this_week', 'Cette semaine'),
            ('upcoming', 'À venir'),
        )

    def queryset(self, request, queryset):
        today = timezone.localdate()
        if self.value() == 'today':
            return queryset.filter(appointment_date__date=today)
        if self.value() == 'this_week':
            week_start = today - timedelta(days=today.weekday())
            week_end = week_start + timedelta(days=6)
            return queryset.filter(
                appointment_date__date__range=(week_start, week_end)
            )
        if self.value() == 'upcoming':
            return queryset.filter(appointment_date__gt=timezone.now())
        return queryset


@admin.action(description='Confirmer les rendez-vous sélectionnés')
def confirm_appointments(model_admin, request, queryset):
    queryset.update(
        status=Appointment.Status.CONFIRMED,
        updated_at=timezone.now(),
    )


@admin.action(description='Annuler les rendez-vous sélectionnés')
def cancel_appointments(model_admin, request, queryset):
    queryset.update(
        status=Appointment.Status.CANCELLED,
        updated_at=timezone.now(),
    )


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        'appointment_date',
        'doctor',
        'patient',
        'duration_minutes',
        'status',
    )
    list_filter = ('status', 'doctor', DateRangeFilter)
    search_fields = (
        'patient__last_name',
        'patient__national_id',
        'doctor__last_name',
        'doctor__license_number',
    )
    ordering = ('-appointment_date',)
    list_per_page = 20
    autocomplete_fields = ('doctor', 'patient')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Participants', {'fields': ('doctor', 'patient')}),
        (
            'Planification',
            {'fields': ('appointment_date', 'duration_minutes', 'status')},
        ),
        ('Dossier', {'fields': ('reason', 'prescription')}),
        ('Suivi', {'fields': ('created_at', 'updated_at')}),
    )
    actions = (confirm_appointments, cancel_appointments)
