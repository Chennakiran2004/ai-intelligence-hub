
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import UserPreference
from .serializers import UserPreferenceSerializer
from .constants import AVAILABLE_TOPICS


class UserPreferenceView(generics.RetrieveUpdateAPIView):
    serializer_class = UserPreferenceSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        preference, created = UserPreference.objects.get_or_create(
            user=self.request.user
        )
        return preference


class AvailableTopicsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "topics": AVAILABLE_TOPICS
        })
