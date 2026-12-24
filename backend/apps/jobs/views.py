from django.conf import settings
from django.utils.crypto import constant_time_compare
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .dispatch import expire_stale_jobs
from .models import GenerationJob
from .serializers import GenerationJobSerializer


class GenerationJobListView(generics.ListAPIView):
    serializer_class = GenerationJobSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        expire_stale_jobs(self.request.user)
        return GenerationJob.objects.filter(user=self.request.user).order_by("-created_at")[:20]


class GenerationJobDetailView(generics.RetrieveAPIView):
    serializer_class = GenerationJobSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "id"

    def get_queryset(self):
        expire_stale_jobs(self.request.user)
        return GenerationJob.objects.filter(user=self.request.user)


class RunDailyDigestsView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        secret = settings.CRON_SECRET
        if not secret or not constant_time_compare(request.headers.get("X-Cron-Secret", ""), secret):
            return Response({"error": "Not found."}, status=404)
        from apps.news.tasks import generate_daily_digests_task

        return Response({"queued": generate_daily_digests_task()}, status=202)
