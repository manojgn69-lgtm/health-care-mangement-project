from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied

def role_of(user):
    if not user.is_authenticated: return None
    if user.is_superuser: return "admin"
    p = getattr(user, "profile", None)
    return p.role if p else "receptionist"

# who may see / modify each module (admin can do everything)
ACCESS = {
    "patient":     {"view": ["doctor", "receptionist", "pharmacist"], "edit": ["receptionist"]},
    "doctor":      {"view": ["doctor", "receptionist", "pharmacist"], "edit": []},
    "appointment": {"view": ["doctor", "receptionist"], "edit": ["receptionist", "doctor"]},
    "admission":   {"view": ["doctor", "receptionist"], "edit": ["receptionist", "doctor"]},
    "bed":         {"view": ["doctor", "receptionist"], "edit": []},
    "record":      {"view": ["doctor", "receptionist"], "edit": ["doctor"]},
    "medicine":    {"view": ["doctor", "pharmacist", "receptionist"], "edit": ["pharmacist"]},
    "invoice":     {"view": ["receptionist"], "edit": ["receptionist"]},
}

def can(user, key, action="view"):
    r = role_of(user)
    return r == "admin" or r in ACCESS[key][action]

class ModuleMixin(LoginRequiredMixin):
    key = None; action = "view"
    def dispatch(self, request, *a, **kw):
        if request.user.is_authenticated and not can(request.user, self.key, self.action):
            raise PermissionDenied
        return super().dispatch(request, *a, **kw)
