from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Appointment, Bed, Admission, Medicine, Invoice, Profile
from django.contrib.auth import get_user_model

def push(kind, message):
    layer = get_channel_layer()
    if layer:
        async_to_sync(layer.group_send)("hms_updates", {"type": "hms.event", "payload": {"kind": kind, "message": message}})

@receiver(post_save, sender=Admission)
def sync_bed(sender, instance, **kw):
    bed = instance.bed
    bed.is_occupied = instance.is_active
    bed.save()

@receiver(post_save, sender=Appointment)
def appt_changed(sender, instance, created, **kw):
    verb = "booked" if created else instance.get_status_display().lower()
    push("appointment", f"Appointment {verb}: {instance.patient.name} with {instance.doctor} on {instance.date} {instance.time:%H:%M}")

@receiver(post_save, sender=Bed)
def bed_changed(sender, instance, **kw):
    push("bed", f"Bed {instance} is now {'occupied' if instance.is_occupied else 'available'}")

@receiver(post_save, sender=Medicine)
def stock_changed(sender, instance, **kw):
    if instance.is_low: push("stock", f"Low stock: {instance.name} ({instance.stock} left)")

@receiver(post_save, sender=Invoice)
def invoice_changed(sender, instance, **kw): push("billing", f"Invoice #{instance.pk} is {instance.status}")

@receiver(post_save, sender=get_user_model())
def make_profile(sender, instance, created, **kw):
    if created: Profile.objects.get_or_create(user=instance, defaults={"role": "admin" if instance.is_superuser else "receptionist"})
