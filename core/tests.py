from datetime import time
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.core.management import call_command
from .models import *

class SmokeTests(TestCase):
    def setUp(self): call_command("seed_demo", verbosity=0)
    def login(self, u):
        c = Client(); c.login(username=u, password="hms12345"); return c
    def test_pages_for_admin(self):
        c = self.login("admin")
        for n in ["dashboard", "patient_list", "doctor_list", "appointment_list", "admission_list",
                  "bed_list", "record_list", "medicine_list", "invoice_list", "stats"]:
            from django.urls import reverse
            self.assertEqual(c.get(reverse(n)).status_code, 200, n)
    def test_role_restrictions(self):
        self.assertEqual(self.login("pharmacy").get("/invoices/").status_code, 403)
        self.assertEqual(self.login("reception").get("/records/").status_code, 200)
        self.assertEqual(self.login("reception").get("/records/add/").status_code, 403)
        self.assertEqual(self.login("reception").get("/medicines/").status_code, 200)
        self.assertEqual(self.login("reception").get("/medicines/add/").status_code, 403)
        self.assertEqual(self.login("pharmacy").get("/medicines/").status_code, 200)
    def test_double_booking_blocked(self):
        c = self.login("reception"); p = Patient.objects.first(); d = Doctor.objects.first()
        data = {"patient": p.pk, "doctor": d.pk, "date": "2030-01-01", "time": "10:00", "status": "booked", "reason": "x"}
        c.post("/appointments/add/", data); r = c.post("/appointments/add/", data)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Appointment.objects.filter(date="2030-01-01").count(), 1)
    def test_admit_and_discharge(self):
        p = Patient.objects.first(); d = Doctor.objects.first(); b = Bed.objects.first()
        a = Admission.objects.create(patient=p, bed=b, doctor=d); b.refresh_from_db(); self.assertTrue(b.is_occupied)
        self.login("reception").post(f"/admissions/{a.pk}/discharge/")
        b.refresh_from_db(); self.assertFalse(b.is_occupied); self.assertTrue(Invoice.objects.exists())


class RegisterTests(TestCase):
    def test_register_creates_user_with_role(self):
        r = Client().post("/register/", {"first_name": "Asha", "username": "asha", "email": "", "role": "pharmacist",
                                         "password1": "Str0ngPass!42", "password2": "Str0ngPass!42"})
        self.assertRedirects(r, "/login/")
        self.assertEqual(User.objects.get(username="asha").profile.role, "pharmacist")
    def test_admin_role_not_allowed(self):
        r = Client().post("/register/", {"first_name": "X", "username": "x", "role": "admin",
                                         "password1": "Str0ngPass!42", "password2": "Str0ngPass!42"})
        self.assertEqual(r.status_code, 200); self.assertFalse(User.objects.filter(username="x").exists())
    def test_login_page_has_register_button(self):
        self.assertContains(Client().get("/login/"), "/register/")
