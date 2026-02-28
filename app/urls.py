from django.urls import path
from .views import (
    home,
    register,
    login,
    login_validation,
    doctorsDashboard,
    patientsDashboard,
    logout_view,
)

urlpatterns = [
    # Public pages
    path("", home),
    path("register/", home),  # Serve the registration page on /register/
    path("login/", login),
    path("logout/", logout_view),

    # API endpoints
    path("api/register/", register),
    path("login_validation/", login_validation),

    # Dashboards
    path("doctorsDashboard/<int:id>/", doctorsDashboard),
    path("doctorsDashboard/<int:id>/appointments", doctorsDashboard),
    path("doctorsDashboard/<int:id>/profile", doctorsDashboard),
    path("patientsDashboard/<int:id>/", patientsDashboard),
    path("patientsDashboard/<int:id>/appointments/book_appt/", patientsDashboard),
    path("patientsDashboard/<int:id>/appointments", patientsDashboard),
    path("patientsDashboard/<int:id>/profile", patientsDashboard),
]