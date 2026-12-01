from django.contrib import admin
from .models import Appointment

# Register your models here.
#admin.site.register(Appointment)
def confirmed_appointments(modeladmin, request, queryset):
    queryset.update(status='confirmed')
@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('reason', 'status','duration_minutes', 'appointment_date')
    list_filter = ('status', 'appointment_date')
    list_editable = ('status', 'duration_minutes')
    search_fields = ('reason', 'status', 'appointment_date')
    actions = [confirmed_appointments]
    ordering = ('appointment_date',)
    fieldsets = (
        ('Description', {
            'fields': ('reason', 'status', 'prescription')
        }),
        ("date + duration", {
            'fields': ('appointment_date', 'duration_minutes')
        }),
        ("patient/doctor", {
            'fields': ('patient', 'doctor')
        }),
        ("planification", {
            'fields': ('created_at', 'updated_at')
        }),


    )
    readonly_fields = ('created_at', 'updated_at')