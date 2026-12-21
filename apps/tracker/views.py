from django.db.models import Count
from rest_framework import generics, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .filters import JobApplicationFilter
from .models import Company, Interview, JobApplication, Reminder
from .serializers import (
    CompanySerializer,
    InterviewSerializer,
    JobApplicationSerializer,
    RegisterSerializer,
    ReminderSerializer,
)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class CompanyViewSet(viewsets.ModelViewSet):
    serializer_class = CompanySerializer
    search_fields = ["name", "location"]
    ordering_fields = ["name", "created_at"]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Company.objects.none()
        return Company.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class JobApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = JobApplicationSerializer
    filterset_class = JobApplicationFilter
    search_fields = ["role_title", "company__name", "notes"]
    ordering_fields = ["created_at", "applied_date", "next_follow_up"]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return JobApplication.objects.none()
        return (
            JobApplication.objects.filter(owner=self.request.user)
            .select_related("company")
            .prefetch_related("interviews")
        )

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=False, methods=["get"])
    def stats(self, request):
        """Pipeline summary: application counts grouped by status."""
        rows = (
            self.get_queryset()
            .values("status")
            .annotate(count=Count("id"))
            .order_by("status")
        )
        return Response({row["status"]: row["count"] for row in rows})


class InterviewViewSet(viewsets.ModelViewSet):
    serializer_class = InterviewSerializer
    ordering_fields = ["scheduled_at"]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Interview.objects.none()
        return Interview.objects.filter(application__owner=self.request.user).select_related("application")

    def perform_create(self, serializer):
        application = serializer.validated_data["application"]
        if application.owner != self.request.user:
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("Application does not belong to you.")
        serializer.save()


class ReminderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ReminderSerializer

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Reminder.objects.none()
        return Reminder.objects.filter(application__owner=self.request.user)
