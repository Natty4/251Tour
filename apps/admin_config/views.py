"""Admin config API views."""
from rest_framework import generics, status
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AdminSettings, AccessLevel
from .serializers import AdminSettingsSerializer, AccessLevelSerializer


class AdminSettingsView(APIView):
    """Get/update admin settings."""
    permission_classes = [IsAdminUser]

    def get(self, request):
        settings = AdminSettings.get_settings()
        serializer = AdminSettingsSerializer(settings)
        return Response(serializer.data)

    def patch(self, request):
        settings = AdminSettings.get_settings()
        serializer = AdminSettingsSerializer(settings, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_by=request.user)
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AccessLevelListView(generics.ListAPIView):
    """List access levels."""
    queryset = AccessLevel.objects.all()
    serializer_class = AccessLevelSerializer
    permission_classes = [IsAdminUser]


class AccessLevelDetailView(generics.RetrieveUpdateAPIView):
    """Update access level."""
    queryset = AccessLevel.objects.all()
    serializer_class = AccessLevelSerializer
    permission_classes = [IsAdminUser]
