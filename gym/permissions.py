from rest_framework.permissions import BasePermission

class TotpRequired(BasePermission):
    message = "Нельзя"
    def has_permission(self, request, view):
        return bool(request.user and request.session.get('totp_activated', False))

   