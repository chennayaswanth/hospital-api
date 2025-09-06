from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsOwnerForPatients(BasePermission):
   

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user

    def has_permission(self, request, view):
        
        return True
