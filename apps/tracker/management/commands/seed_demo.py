"""Seed demo data (fictional companies only — no real personal data)."""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.tracker.models import Company, Interview, JobApplication

User = get_user_model()


class Command(BaseCommand):
    help = "Create a demo user with fictional companies/applications/interviews."

    def handle(self, *args, **options):
        user, _ = User.objects.get_or_create(
            username="demo", defaults={"email": "demo@example.com"}
        )
        user.set_password("demo-password-123")
        user.save()

        today = timezone.localdate()
        samples = [
            ("Acme Cloud", "Backend Engineer", JobApplication.Status.INTERVIEW, today - timedelta(days=10), today),
            ("Northwind Labs", "Python Developer", JobApplication.Status.APPLIED, today - timedelta(days=4), today + timedelta(days=3)),
            ("Globex", "Full-Stack Developer", JobApplication.Status.SAVED, None, None),
        ]
        for name, role, status, applied, follow_up in samples:
            company, _ = Company.objects.get_or_create(owner=user, name=name)
            application, _ = JobApplication.objects.get_or_create(
                owner=user,
                company=company,
                role_title=role,
                defaults={
                    "status": status,
                    "applied_date": applied,
                    "next_follow_up": follow_up,
                    "source": "company site",
                    "resume_version": "backend-v1",
                },
            )
            if status == JobApplication.Status.INTERVIEW:
                Interview.objects.get_or_create(
                    application=application,
                    round_name="Technical",
                    defaults={"scheduled_at": timezone.now() + timedelta(days=2)},
                )
        self.stdout.write(self.style.SUCCESS("Demo data seeded. Login: demo / demo-password-123"))
