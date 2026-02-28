from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator

# Create your models here.
class Doctor(models.Model):
    name=models.CharField(max_length=50)
    email=models.EmailField(unique=True)
    phNum=models.CharField(max_length=15)
    # Store hashed password (Django-style)
    password=models.CharField(max_length=128)
    c_password=models.CharField(max_length=128)
    role=models.CharField(max_length=15)
    specialization=models.CharField(max_length=50, null=True, blank=True)

    def __str__(self):
        return self.name

class Appointments(models.Model):
    patient = models.ForeignKey(
        "Patient",
        on_delete=models.CASCADE
    )
    doctor = models.ForeignKey(
        "Doctor",
        on_delete=models.CASCADE
    )

    problem = models.CharField(max_length=200)

    apt_time = models.DateTimeField()

    apt_status = models.CharField(
        max_length=20,
        choices = [
            ("pending","Pending"),("done","Done"),("rejected","Rejected")

        ],
        default="pending"

    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.doctor.name} and {self.patient.name}"

class Patient(models.Model):
    name=models.CharField(max_length=50)
    email=models.EmailField(unique=True)
    phNum=models.CharField(max_length=15)
    age=models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(150)],
    )
    # Store hashed password (Django-style)
    password=models.CharField(max_length=128)
    c_password=models.CharField(max_length=128)
    role=models.CharField(max_length=15)

    def __str__(self):
        return self.name