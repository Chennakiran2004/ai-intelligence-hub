from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import GenerationJob
from .serializers import GenerationJobSerializer


class GenerationJobListView(generics.ListAPIView):
    serializer_class = GenerationJobSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return GenerationJob.objects.filter(user=self.request.user)


class GenerationJobDetailView(generics.RetrieveAPIView):
    serializer_class = GenerationJobSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "id"

    def get_queryset(self):
        return GenerationJob.objects.filter(user=self.request.user)
