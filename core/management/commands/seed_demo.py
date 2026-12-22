from datetime import time, date, timedelta
from decimal import Decimal
from django.utils import timezone
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from core.models import *

class Command(BaseCommand):
    help = "Create demo users (admin/doctor/reception/pharmacy, password: hms12345) and sample data"
    def handle(self, *a, **kw):
        for name, role in [("admin", "admin"), ("doctor", "doctor"), ("reception", "receptionist"), ("pharmacy", "pharmacist")]:
            u, new = User.objects.get_or_create(username=name, defaults={"is_superuser": role == "admin", "is_staff": role == "admin"})
            if new: u.set_password("hms12345"); u.save()
            Profile.objects.update_or_create(user=u, defaults={"role": role})
        cardio, _ = Department.objects.get_or_create(name="Cardiology")
        gen, _ = Department.objects.get_or_create(name="General Medicine")
        d1, _ = Doctor.objects.get_or_create(name="Anita Rao", department=cardio, defaults={"specialization": "Cardiologist", "user": User.objects.get(username="doctor")})
        d2, _ = Doctor.objects.get_or_create(name="Ravi Kumar", department=gen, defaults={"specialization": "Physician"})
        for wname, ch in [("General Ward", 1000), ("ICU", 5000)]:
            w, _ = Ward.objects.get_or_create(name=wname, defaults={"daily_charge": ch})
            for i in range(1, 7): Bed.objects.get_or_create(ward=w, number=f"{wname[0]}{i}")
        p1, _ = Patient.objects.get_or_create(name="Suresh Patel", defaults={"age": 45, "gender": "M", "phone": "9876543210", "blood_group": "B+"})
        p2, _ = Patient.objects.get_or_create(name="Meena Iyer", defaults={"age": 32, "gender": "F", "phone": "9123456780", "blood_group": "O+"})
        Appointment.objects.get_or_create(patient=p1, doctor=d1, date=date.today(), time=time(10, 0), defaults={"reason": "Chest pain"})
        Appointment.objects.get_or_create(patient=p2, doctor=d2, date=date.today() + timedelta(days=1), time=time(11, 30), defaults={"reason": "Fever"})
        for n, s, r, p in [("Paracetamol 500mg", 200, 50, 2), ("Amoxicillin 250mg", 15, 30, 8), ("Insulin", 40, 20, 150)]:
            Medicine.objects.get_or_create(name=n, defaults={"stock": s, "reorder_level": r, "unit_price": p})
        self.more_data(d1, d2)
        self.stdout.write(self.style.SUCCESS("Demo data ready. Login: admin / doctor / reception / pharmacy  — password hms12345"))

    def more_data(self, d1, d2):
        today, now = date.today(), timezone.now()
        depts = {n: Department.objects.get_or_create(name=n)[0] for n in
                 ["Orthopedics", "Pediatrics", "Gynecology", "Neurology", "Dermatology"]}
        docs = [d1, d2]
        for name, dept, spec, fee in [("Vikram Shah", "Orthopedics", "Orthopedic Surgeon", 700), ("Priya Nair", "Pediatrics", "Pediatrician", 500),
                                      ("Sunita Menon", "Gynecology", "Gynecologist", 650), ("Arjun Reddy", "Neurology", "Neurologist", 900),
                                      ("Kavya Hegde", "Dermatology", "Dermatologist", 600)]:
            docs.append(Doctor.objects.get_or_create(name=name, department=depts[dept], defaults={"specialization": spec, "consultation_fee": fee, "phone": "98450" + str(10000 + len(docs) * 137)})[0])
        for wname, ch in [("Private Room", 3000), ("Pediatric Ward", 1200)]:
            w, _ = Ward.objects.get_or_create(name=wname, defaults={"daily_charge": ch})
            for i in range(1, 5): Bed.objects.get_or_create(ward=w, number=f"{wname[0]}{i}")

        people = [("Arun Sharma", 58, "M", "A+"), ("Lakshmi Devi", 67, "F", "B+"), ("Rohan Mehta", 24, "M", "O-"), ("Fatima Khan", 41, "F", "AB+"),
                  ("Karthik Subramanian", 36, "M", "O+"), ("Divya Joshi", 29, "F", "A-"), ("Mohammed Irfan", 52, "M", "B-"), ("Anjali Gupta", 8, "F", "O+"),
                  ("Sanjay Verma", 63, "M", "A+"), ("Neha Kulkarni", 33, "F", "B+"), ("Pooja Bhat", 27, "F", "O+"), ("Rahul Desai", 46, "M", "AB-"),
                  ("Geeta Pillai", 71, "F", "A+"), ("Aditya Nambiar", 12, "M", "B+"), ("Shweta Rao", 38, "F", "O+")]
        pats = [Patient.objects.get_or_create(name=n, defaults={"age": a, "gender": g, "blood_group": b,
                "phone": f"9{8000000000 + i * 7919311:09d}"[:10], "address": f"{10 + i}, MG Road, Bengaluru"})[0] for i, (n, a, g, b) in enumerate(people)]
        pats = list(Patient.objects.all())

        reasons = ["Fever and cough", "Knee pain", "Routine checkup", "Skin rash", "Headache", "Child vaccination", "Back pain", "Follow-up visit", "Prenatal checkup", "High blood pressure"]
        slots = [time(9, 30), time(10, 30), time(11, 0), time(12, 0), time(14, 0), time(15, 30), time(16, 30)]
        n = 0
        for off in [-6, -4, -3, -2, -1, 0, 0, 1, 2, 3, 5]:
            for k in range(3):
                pat, doc, slot = pats[n % len(pats)], docs[(n + k) % len(docs)], slots[(n * 2 + k) % len(slots)]
                st = "completed" if off < 0 else "booked"
                if n % 9 == 4: st = "cancelled"
                a = Appointment(patient=pat, doctor=doc, date=today + timedelta(days=off), time=slot, reason=reasons[n % len(reasons)], status=st)
                if not Appointment.objects.filter(doctor=doc, date=a.date, time=slot).exists(): a.save()
                n += 1

        def bed(ward, num): return Bed.objects.get(ward__name=ward, number=num)
        for pat, ward, num, doc, diag, days in [(pats[0], "ICU", "I2", docs[0], "Acute myocardial infarction", 3), (pats[1], "General Ward", "G3", docs[1], "Pneumonia", 2),
                                                (pats[2], "General Ward", "G4", docs[2], "Femur fracture", 4), (pats[7], "Pediatric Ward", "P1", docs[3], "Dengue fever", 1),
                                                (pats[9], "Private Room", "P2", docs[4], "Post-delivery care", 2)]:
            if not Admission.objects.filter(patient=pat, discharged_on__isnull=True).exists():
                Admission.objects.create(patient=pat, bed=bed(ward, num), doctor=doc, diagnosis=diag, admitted_on=now - timedelta(days=days))
        if not Admission.objects.filter(patient=pats[3]).exists():
            Admission.objects.create(patient=pats[3], bed=bed("General Ward", "G2"), doctor=docs[1], diagnosis="Typhoid", admitted_on=now - timedelta(days=9), discharged_on=now - timedelta(days=4))
            Bed.objects.filter(ward__name="General Ward", number="G2").update(is_occupied=False)

        records = [("Hypertension", "Amlodipine 5mg once daily", "BP 150/95. Advised low-salt diet, review in 2 weeks."),
                   ("Viral fever", "Paracetamol 500mg thrice daily for 3 days", "Rest and fluids. Return if fever persists beyond 3 days."),
                   ("Type 2 diabetes", "Metformin 500mg twice daily", "HbA1c 7.8. Diet counselling given."),
                   ("Allergic dermatitis", "Cetirizine 10mg at night, topical steroid cream", "Avoid known triggers."),
                   ("Lower back strain", "Ibuprofen 400mg after meals, physiotherapy", "Avoid heavy lifting for 2 weeks."),
                   ("Migraine", "Sumatriptan 50mg as needed", "Keep a headache diary.")]
        if not MedicalRecord.objects.exists():
            for i, (d, rx, nt) in enumerate(records * 2):
                MedicalRecord.objects.create(patient=pats[i % len(pats)], doctor=docs[i % len(docs)], visit_date=today - timedelta(days=i * 3 + 1), diagnosis=d, prescription=rx, notes=nt)

        for nm, st, ro, pr, ex in [("Metformin 500mg", 300, 80, 3, 400), ("Amlodipine 5mg", 250, 80, 4, 500), ("Cetirizine 10mg", 18, 50, 2, 300), ("Ibuprofen 400mg", 400, 100, 3, 250),
                                   ("Omeprazole 20mg", 120, 60, 5, 450), ("Azithromycin 500mg", 25, 40, 22, 120), ("ORS Sachet", 500, 100, 12, 700),
                                   ("Cough Syrup 100ml", 45, 40, 65, 200), ("Atorvastatin 10mg", 210, 70, 9, 600), ("Salbutamol Inhaler", 12, 25, 180, 90), ("Vitamin D3 60k", 150, 50, 30, 20)]:
            Medicine.objects.get_or_create(name=nm, defaults={"stock": st, "reorder_level": ro, "unit_price": nm and pr, "expiry": today + timedelta(days=ex)})
        for m in Medicine.objects.filter(expiry__isnull=True): m.expiry = today + timedelta(days=365); m.save()

        if Invoice.objects.count() < 5:
            for i, (desc, amt) in enumerate([("Consultation", 500), ("Room charges - 4 days", 20000), ("X-Ray", 1200), ("Blood tests", 1800), ("ICU charges - 3 days", 15000),
                                             ("Consultation", 700), ("Pharmacy bill", 2350), ("Minor surgery", 18000), ("Consultation", 650), ("Vaccination", 900)]):
                Invoice.objects.create(patient=pats[i % len(pats)], description=desc, amount=Decimal(amt), status="paid" if i % 3 else "unpaid")
