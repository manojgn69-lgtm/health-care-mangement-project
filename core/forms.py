from django import forms
from .models import *

class StyledForm(forms.ModelForm):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        for f in self.fields.values():
            f.widget.attrs.setdefault("class", "input")

def make_form(model, exclude=()):
    widgets = {}
    for f in model._meta.fields:
        if f.get_internal_type() == "DateField": widgets[f.name] = forms.DateInput(attrs={"type": "date"})
        if f.get_internal_type() == "TimeField": widgets[f.name] = forms.TimeInput(attrs={"type": "time"})
    meta = type("Meta", (), {"model": model, "exclude": list(exclude), "widgets": widgets})
    return type(f"{model.__name__}Form", (StyledForm,), {"Meta": meta})

PatientForm = make_form(Patient)
DoctorForm = make_form(Doctor, ["user"])
AppointmentForm = make_form(Appointment)
class AdmissionForm(make_form(Admission, ["discharged_on"])):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.fields["bed"].queryset = Bed.objects.filter(is_occupied=False)
MedicalRecordForm = make_form(MedicalRecord)
MedicineForm = make_form(Medicine)
InvoiceForm = make_form(Invoice)


from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

class RegisterForm(UserCreationForm):
    """Self-registration. Admin role is deliberately not offered here."""
    first_name = forms.CharField(max_length=60, label="Full name")
    email = forms.EmailField(required=False)
    role = forms.ChoiceField(choices=[r for r in ROLES if r[0] != "admin"], initial="receptionist")

    class Meta:
        model = get_user_model()
        fields = ("first_name", "username", "email", "role", "password1", "password2")

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        for f in self.fields.values():
            f.widget.attrs.setdefault("class", "input")

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:  # signal creates the Profile as receptionist; apply chosen role
            Profile.objects.update_or_create(user=user, defaults={"role": self.cleaned_data["role"]})
        return user
