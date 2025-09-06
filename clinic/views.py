from django.contrib.auth import get_user_model
from rest_framework import viewsets, generics, status, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Patient, Doctor, PatientDoctorMapping
from .serializers import (
    RegisterSerializer,
    PatientSerializer,
    DoctorSerializer,
    PatientDoctorMappingSerializer,
)

User = get_user_model()  


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        resp = super().create(request, *args, **kwargs)
        
        user = User.objects.get(email=request.data["email"])
        refresh = RefreshToken.for_user(user)
        resp.data = {
            "message": "Registered successfully",
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }
        return resp






class PatientViewSet(viewsets.ModelViewSet):
    serializer_class = PatientSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        
        return Patient.objects.filter(owner=self.request.user).order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)



class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.all().order_by("-created_at")
    serializer_class = DoctorSerializer

    def get_permissions(self):
       
        if self.request.method in ("GET",):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]



class MappingViewSet(viewsets.ModelViewSet):
    queryset = PatientDoctorMapping.objects.select_related("patient", "doctor").order_by("-created_at")
    serializer_class = PatientDoctorMappingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
       
        return (
            PatientDoctorMapping.objects
            .filter(patient__owner=self.request.user)
            .select_related("patient", "doctor")
            .order_by("-created_at")
        )

    def perform_create(self, serializer):
        patient = serializer.validated_data["patient"]
        if patient.owner != self.request.user:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You can only map doctors to your own patients.")
        serializer.save()

   
    @action(detail=False, methods=["get"], url_path=r"(?P<patient_id>\d+)")
    def list_for_patient(self, request, patient_id=None):
        qs = self.get_queryset().filter(patient_id=patient_id)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
