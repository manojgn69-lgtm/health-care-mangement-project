from django.contrib.auth import views as auth
from django.urls import path, include
from rest_framework import routers, viewsets, serializers
from . import views as v
from .models import *

def api_viewset(model):
    s = type("S", (serializers.ModelSerializer,), {"Meta": type("Meta", (), {"model": model, "fields": "__all__"})})
    return type(model.__name__ + "VS", (viewsets.ModelViewSet,), {"queryset": model.objects.all(), "serializer_class": s})

router = routers.DefaultRouter()
for name, m in [("patients", Patient), ("doctors", Doctor), ("appointments", Appointment),
                ("beds", Bed), ("admissions", Admission), ("medicines", Medicine), ("invoices", Invoice)]:
    router.register(name, api_viewset(m))

urlpatterns = [
    path("login/", auth.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("register/", v.register, name="register"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("", v.dashboard, name="dashboard"),
    path("stats/", v.stats_api, name="stats"),
    path("beds/", v.BedList.as_view(), name="bed_list"),
    path("patients/<int:pk>/", v.patient_detail, name="patient_detail"),
    path("admissions/<int:pk>/discharge/", v.discharge, name="discharge"),
    path("invoices/<int:pk>/paid/", v.mark_paid, name="mark_paid"),
    path("appointments/<int:pk>/cancel/", v.cancel_appointment, name="cancel_appointment"),
    path("api/", include(router.urls)),
]
for key, views in [("patient", v.patient_views), ("doctor", v.doctor_views), ("appointment", v.appointment_views),
                   ("admission", v.admission_views), ("record", v.record_views),
                   ("medicine", v.medicine_views), ("invoice", v.invoice_views)]:
    L, C, U, D = views
    urlpatterns += [path(f"{key}s/", L, name=f"{key}_list"), path(f"{key}s/add/", C, name=f"{key}_add"),
                    path(f"{key}s/<int:pk>/edit/", U, name=f"{key}_edit"),
                    path(f"{key}s/<int:pk>/delete/", D, name=f"{key}_delete")]
