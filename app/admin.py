from django.contrib import admin
from .models import Doctor, Patient, Appointments


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phNum", "role", "specialization")
    search_fields = ("name", "email", "phNum", "specialization")
    list_filter = ("role", "specialization")


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phNum", "age", "role")
    search_fields = ("name", "email", "phNum")
    list_filter = ("role",)


@admin.register(Appointments)
class AppointmentsAdmin(admin.ModelAdmin):
    list_display = ("patient", "doctor", "problem", "apt_time", "apt_status", "created_at")
    list_filter = ("apt_status", "doctor")
    search_fields = ("patient__name", "doctor__name", "problem")
    autocomplete_fields = ("patient", "doctor")
