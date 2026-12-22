from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from .forms import *
from .models import *
from .permissions import ModuleMixin, can, role_of

def stats():
    today = timezone.localdate()
    return {
        "appointments_today": Appointment.objects.filter(date=today, status="booked").count(),
        "patients": Patient.objects.count(),
        "beds_free": Bed.objects.filter(is_occupied=False).count(),
        "beds_total": Bed.objects.count(),
        "admitted": Admission.objects.filter(discharged_on__isnull=True).count(),
        "low_stock": sum(1 for m in Medicine.objects.all() if m.is_low),
        "unpaid": str(Invoice.objects.filter(status="unpaid").aggregate(s=Sum("amount"))["s"] or 0),
        "revenue": str(Invoice.objects.filter(status="paid").aggregate(s=Sum("amount"))["s"] or 0),
    }

@login_required
def dashboard(request):
    ctx = {"stats": stats(), "role": role_of(request.user),
           "todays": Appointment.objects.filter(date=timezone.localdate()).select_related("patient", "doctor")[:8],
           "beds": Bed.objects.select_related("ward")}
    return render(request, "core/dashboard.html", ctx)

@login_required
def stats_api(request): return JsonResponse(stats())

def crud(key, model, form, title, columns, order=None, search=()):
    """Build list/create/update/delete views for a module."""
    class L(ModuleMixin, ListView):
        template_name = "core/list.html"; context_object_name = "items"; paginate_by = 15
        def get_queryset(self):
            qs = model.objects.all()
            q = self.request.GET.get("q")
            if q and search:
                cond = Q()
                for f in search: cond |= Q(**{f + "__icontains": q})
                qs = qs.filter(cond)
            return qs
        def get_context_data(self, **kw):
            c = super().get_context_data(**kw)
            c.update(title=title, key=key, columns=columns, searchable=bool(search),
                     can_edit=can(self.request.user, key, "edit"))
            c["rows"] = [[getattr(o, col) if not callable(getattr(o, col, None)) else getattr(o, col)() for col in columns] for o in c["items"]]
            c["rows"] = list(zip(c["items"], c["rows"]))
            return c
    L.key = key
    class C(ModuleMixin, CreateView):
        template_name = "core/form.html"; form_class = form; action = "edit"
        success_url = reverse_lazy(f"{key}_list")
        def get_context_data(self, **kw): c = super().get_context_data(**kw); c["title"] = f"Add {title}"; return c
        def form_valid(self, f): messages.success(self.request, "Saved."); return super().form_valid(f)
    C.key = key
    class U(C, UpdateView):
        def get_context_data(self, **kw): c = super().get_context_data(**kw); c["title"] = f"Edit {title}"; return c
    class D(ModuleMixin, DeleteView):
        template_name = "core/confirm_delete.html"; action = "edit"; model_ = model
        success_url = reverse_lazy(f"{key}_list")
    D.model = model; D.key = key
    C.model = model; U.model = model; L.model = model
    return L.as_view(), C.as_view(), U.as_view(), D.as_view()

patient_views = crud("patient", Patient, PatientForm, "Patients", ["id", "name", "age", "gender", "phone", "blood_group"], search=("name", "phone"))
doctor_views = crud("doctor", Doctor, DoctorForm, "Doctors", ["name", "department", "specialization", "phone", "consultation_fee"], search=("name", "specialization"))
appointment_views = crud("appointment", Appointment, AppointmentForm, "Appointments", ["patient", "doctor", "date", "time", "status"], search=("patient__name", "doctor__name"))
admission_views = crud("admission", Admission, AdmissionForm, "Admissions", ["patient", "bed", "doctor", "admitted_on", "discharged_on"], search=("patient__name",))
record_views = crud("record", MedicalRecord, MedicalRecordForm, "Medical Records", ["patient", "doctor", "visit_date", "diagnosis"], search=("patient__name", "diagnosis"))
medicine_views = crud("medicine", Medicine, MedicineForm, "Pharmacy", ["name", "stock", "reorder_level", "unit_price", "expiry"], search=("name",))
invoice_views = crud("invoice", Invoice, InvoiceForm, "Billing", ["id", "patient", "description", "amount", "status"], search=("patient__name", "description"))

class BedList(ModuleMixin, ListView):
    key = "bed"; template_name = "core/beds.html"; model = Bed; context_object_name = "beds"

@login_required
def discharge(request, pk):
    adm = get_object_or_404(Admission, pk=pk)
    if not can(request.user, "admission", "edit"): return redirect("dashboard")
    if adm.is_active:
        adm.discharged_on = timezone.now(); adm.save()
        Invoice.objects.create(patient=adm.patient, description=f"Room charges: {adm.bed.ward} x {adm.days} day(s)",
                               amount=Decimal(adm.days) * adm.bed.ward.daily_charge)
        messages.success(request, "Patient discharged and room-charge invoice created.")
    return redirect("admission_list")

@login_required
def mark_paid(request, pk):
    inv = get_object_or_404(Invoice, pk=pk)
    if can(request.user, "invoice", "edit") and request.method == "POST":
        inv.status = "paid"; inv.save()
    return redirect("invoice_list")

@login_required
def cancel_appointment(request, pk):
    ap = get_object_or_404(Appointment, pk=pk)
    if can(request.user, "appointment", "edit") and request.method == "POST":
        ap.status = "cancelled"; ap.save()
    return redirect("appointment_list")

@login_required
def patient_detail(request, pk):
    p = get_object_or_404(Patient, pk=pk)
    return render(request, "core/patient_detail.html", {
        "p": p, "appointments": p.appointment_set.all(), "invoices": p.invoice_set.all(),
        "records": p.medicalrecord_set.all() if can(request.user, "record") else None,
        "admissions": p.admission_set.all()})


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Account created. You can sign in now.")
        return redirect("login")
    return render(request, "registration/register.html", {"form": form})
