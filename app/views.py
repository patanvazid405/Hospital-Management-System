from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import IntegrityError
from django.contrib.auth.hashers import make_password, check_password
from django.views.decorators.csrf import csrf_exempt
from rest_framework.response import Response
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from .models import Doctor, Patient, Appointments
# Create your views here.
def home(req):
    return render(req,"Register.html")


def _require_session(req, expected_id, expected_role):
    """
    Simple helper to ensure the current request matches the logged-in user.
    Redirects to login page if not authenticated/authorized.
    """
    user_id = req.session.get("user_id")
    role = req.session.get("role")
    if user_id != expected_id or role != expected_role:
        messages.error(req, "Please login again to continue.")
        return redirect("/login/")
    return None


def patientsDashboard(req, id):
    patient = get_object_or_404(Patient, id=id)

    # Protect with session
    guard = _require_session(req, expected_id=id, expected_role="Patient")
    if guard:
        return guard

    if "appointments" in req.path:
        # Show "My Appointments" list
        if "book_appt" in req.path:
            if req.method == "POST":
                doctor_id = req.POST.get("doctor_id")
                problem = req.POST.get("problem", "")
                apt_time = req.POST.get("apt_time")
                if doctor_id and apt_time:
                    try:
                        doctor = Doctor.objects.get(id=doctor_id)
                        Appointments.objects.create(
                            patient=patient,
                            doctor=doctor,
                            problem=problem,
                            apt_time=apt_time,
                        )
                        messages.success(req, "Appointment booked successfully!")
                    except (Doctor.DoesNotExist, ValueError):
                        messages.error(req, "Invalid doctor or date. Please try again.")
                else:
                    messages.error(req, "Please fill all required fields.")
                return redirect(f"/patientsDashboard/{id}/appointments/book_appt/")
            template = "book_appt.html"
            doctors = Doctor.objects.all()
            return render(req, template, {"user": patient, "doctors": doctors})
        else:
            # List all this patient's appointments
            appointments = (
                Appointments.objects.filter(patient=patient)
                .select_related("doctor")
                .order_by("-apt_time")
            )
            return render(
                req,
                "patientsAppointments.html",
                {"user": patient, "appointments": appointments},
            )
    elif "profile" in req.path:
        template = "patientsProfile.html"
    else:
        template = "patientsDashboard.html"
    return render(req, template, {"user": patient})

def doctorsDashboard(req, id):
    doctor = get_object_or_404(Doctor, id=id)

    # Protect with session
    guard = _require_session(req, expected_id=id, expected_role="Doctor")
    if guard:
        return guard

    if "appointments" in req.path:
        if req.method == "POST":
            # Update appointment status (done / rejected)
            apt_id = req.POST.get("appointment_id")
            new_status = req.POST.get("apt_status")
            if apt_id and new_status in {"pending", "done", "rejected"}:
                try:
                    appt = Appointments.objects.get(id=apt_id, doctor=doctor)
                    appt.apt_status = new_status
                    appt.save()
                    messages.success(req, "Appointment status updated.")
                except Appointments.DoesNotExist:
                    messages.error(req, "Appointment not found.")
            return redirect(f"/doctorsDashboard/{id}/appointments")

        appointments = (
            Appointments.objects.filter(doctor=doctor)
            .select_related("patient")
            .order_by("-apt_time")
        )
        return render(
            req,
            "doctorsAppointments.html",
            {"user": doctor, "appointments": appointments},
        )
    elif "profile" in req.path:
        template = "doctorsProfile.html"
    else:
        template = "DoctorsDashboard.html"
    return render(req, template, {"user": doctor})


@csrf_exempt
@api_view(["POST"])
@authentication_classes([])  # Disable SessionAuthentication → no DRF CSRF check
@permission_classes([AllowAny])
def login_validation(req):
    # Normalize inputs to avoid case / whitespace issues
    e = (req.data.get("e") or req.data.get("email") or "").strip().lower()
    p = (req.data.get("p") or req.data.get("password") or "").strip()
    r = (req.data.get("r") or req.data.get("role") or "").strip().title()

    if r == "Doctor":
        doctor = Doctor.objects.filter(email__iexact=e).first()
        # Verify hashed password
        if doctor and check_password(p, doctor.password):
            # Save session
            req.session["user_id"] = doctor.id
            req.session["role"] = doctor.role
            return Response(
                {
                    "msg": "doctor login done",
                    "r_url": "doctorsDashboard",
                    "id": doctor.id,
                    "role": doctor.role,
                }
            )
        return Response({"msg": "Invalid email or password"})
    elif r == "Patient":
        patient = Patient.objects.filter(email__iexact=e).first()
        # Verify hashed password
        if patient and check_password(p, patient.password):
            # Save session
            req.session["user_id"] = patient.id
            req.session["role"] = patient.role
            return Response(
                {
                    "msg": "patient login done",
                    "r_url": "patientsDashboard",
                    "id": patient.id,
                    "role": patient.role,
                }
            )
        return Response({"msg": "Invalid email or password"})
    else:
        return Response({"msg": "Please select a valid role (Doctor or Patient)"})        


@api_view(["GET"])
def login(req):
    return render(req,"Login.html")


def logout_view(req):
    """
    Simple logout: clear session and go back to login page.
    """
    req.session.flush()
    messages.success(req, "Logged out successfully.")
    return redirect("/login/")



@csrf_exempt
@api_view(["POST"])
@authentication_classes([])  # Disable SessionAuthentication → no DRF CSRF check
@permission_classes([AllowAny])
def register(req):
    try:
        # Normalize inputs
        n = (req.data.get("n") or "").strip()
        e = (req.data.get("e") or "").strip().lower()
        ph = (req.data.get("ph") or "").strip()
        p = (req.data.get("p") or "").strip()
        cp = (req.data.get("cp") or "").strip()
        r = (req.data.get("r") or "").strip().title()
        spec = (req.data.get("spec") or req.data.get("specialization") or "").strip()
        age_raw = req.data.get("age") if "age" in req.data else req.data.get("a")

        if not all([n, e, ph, p, cp, r]):
            return Response({"msg": "All fields are required"})

        if p != cp:
            return Response({"msg": "Passwords do not match"})

        # Hash password once we've validated it
        hashed_password = make_password(p)

        if r == "Doctor":
            spec_val = spec if spec else None
            try:
                Doctor.objects.create(
                    name=n,
                    email=e,
                    phNum=ph,
                    password=hashed_password,
                    c_password=hashed_password,
                    role=r,
                    specialization=spec_val,
                )
                return Response({"msg": "doctor added successfully", "d_name": n})
            except IntegrityError:
                return Response({"msg": "This email is already registered"})
        if r == "Patient":
            if age_raw is None or str(age_raw).strip() == "":
                return Response({"msg": "Age is required for patient registration"})
            try:
                age_val = int(str(age_raw).strip())
            except Exception:
                return Response({"msg": "Age must be a valid number"})
            if age_val < 0 or age_val > 150:
                return Response({"msg": "Age must be between 0 and 150"})
            try:
                Patient.objects.create(
                    name=n,
                    email=e,
                    phNum=ph,
                    age=age_val,
                    password=hashed_password,
                    c_password=hashed_password,
                    role=r,
                )
                return Response({"msg": "patient added successfully", "p_name": n})
            except IntegrityError:
                return Response({"msg": "This email is already registered"})

        return Response({"msg": "Please select a valid role (Doctor or Patient)"})
    except Exception as ex:
        return Response({"msg": f"Registration failed: {str(ex)}"})