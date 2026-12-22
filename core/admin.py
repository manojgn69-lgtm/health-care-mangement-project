from django.contrib import admin
from .models import *
for m in [Profile, Department, Doctor, Patient, Appointment, Ward, Bed, Admission, MedicalRecord, Medicine, Invoice]:
    admin.site.register(m)
