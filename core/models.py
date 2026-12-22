from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

ROLES = [("admin", "Admin"), ("doctor", "Doctor"), ("receptionist", "Receptionist"), ("pharmacist", "Pharmacist")]

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=ROLES, default="receptionist")
    def __str__(self): return f"{self.user.username} ({self.role})"

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    def __str__(self): return self.name

class Doctor(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=120)
    department = models.ForeignKey(Department, on_delete=models.PROTECT)
    specialization = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    available_from = models.TimeField(default="09:00")
    available_to = models.TimeField(default="17:00")
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2, default=500)
    class Meta: ordering = ["name"]
    def __str__(self): return f"Dr. {self.name}"

class Patient(models.Model):
    GENDER = [("M", "Male"), ("F", "Female"), ("O", "Other")]
    name = models.CharField(max_length=120)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=1, choices=GENDER)
    phone = models.CharField(max_length=20)
    address = models.TextField(blank=True)
    blood_group = models.CharField(max_length=5, blank=True)
    registered_on = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["-id"]
    def __str__(self): return f"{self.name} (#{self.pk})"

class Appointment(models.Model):
    STATUS = [("booked", "Booked"), ("completed", "Completed"), ("cancelled", "Cancelled")]
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    date = models.DateField()
    time = models.TimeField()
    reason = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=12, choices=STATUS, default="booked")
    class Meta: ordering = ["date", "time"]
    def clean(self):
        if self.doctor_id and self.time:
            if not (self.doctor.available_from <= self.time <= self.doctor.available_to):
                raise ValidationError("Doctor is not available at this time.")
            clash = Appointment.objects.filter(doctor=self.doctor, date=self.date, time=self.time,
                                               status="booked").exclude(pk=self.pk)
            if self.status == "booked" and clash.exists():
                raise ValidationError("This doctor already has a booking at that time.")
    def __str__(self): return f"{self.patient} with {self.doctor} on {self.date} {self.time}"

class Ward(models.Model):
    name = models.CharField(max_length=80, unique=True)
    daily_charge = models.DecimalField(max_digits=8, decimal_places=2, default=1500)
    def __str__(self): return self.name

class Bed(models.Model):
    ward = models.ForeignKey(Ward, on_delete=models.CASCADE)
    number = models.CharField(max_length=10)
    is_occupied = models.BooleanField(default=False)
    class Meta: unique_together = ("ward", "number"); ordering = ["ward", "number"]
    def __str__(self): return f"{self.ward} - {self.number}"

class Admission(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    bed = models.ForeignKey(Bed, on_delete=models.PROTECT)
    doctor = models.ForeignKey(Doctor, on_delete=models.PROTECT)
    admitted_on = models.DateTimeField(default=timezone.now)
    discharged_on = models.DateTimeField(null=True, blank=True)
    diagnosis = models.CharField(max_length=200, blank=True)
    class Meta: ordering = ["-admitted_on"]
    @property
    def is_active(self): return self.discharged_on is None
    @property
    def days(self): return max(1, ((self.discharged_on or timezone.now()) - self.admitted_on).days)
    def __str__(self): return f"{self.patient} in {self.bed}"

class MedicalRecord(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.PROTECT)
    visit_date = models.DateField(default=timezone.localdate)
    diagnosis = models.CharField(max_length=200)
    prescription = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    class Meta: ordering = ["-visit_date"]

class Medicine(models.Model):
    name = models.CharField(max_length=120, unique=True)
    stock = models.PositiveIntegerField(default=0)
    reorder_level = models.PositiveIntegerField(default=20)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    expiry = models.DateField(null=True, blank=True)
    class Meta: ordering = ["name"]
    @property
    def is_low(self): return self.stock <= self.reorder_level
    def __str__(self): return self.name

class Invoice(models.Model):
    STATUS = [("unpaid", "Unpaid"), ("paid", "Paid")]
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    description = models.CharField(max_length=200, help_text="e.g. Consultation, Surgery, Room charges")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS, default="unpaid")
    created_on = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["-created_on"]
