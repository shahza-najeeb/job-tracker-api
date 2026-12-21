"""Celery tasks: daily follow-up reminders.

Runs on a Celery Beat schedule (see config/celery.py). For each application
whose follow-up date has arrived and is still in an active stage, a Reminder
row is created (idempotent per application/day). In a real deployment the
`is_sent` flag would be flipped after dispatching email/push; here the
reminder is logged so the pipeline is fully demonstrable without credentials.
"""

import logging

from celery import shared_task
from django.utils import timezone

from .models import JobApplication, Reminder

logger = logging.getLogger(__name__)


@shared_task
def send_due_reminders():
    today = timezone.localdate()
    due = JobApplication.objects.filter(
        next_follow_up__lte=today,
        status__in=[
            JobApplication.Status.APPLIED,
            JobApplication.Status.SCREENING,
            JobApplication.Status.INTERVIEW,
        ],
    ).select_related("company", "owner")

    created = 0
    for application in due:
        _, was_created = Reminder.objects.get_or_create(
            application=application,
            due_date=today,
            defaults={
                "message": (
                    f"Follow up on {application.role_title} at {application.company.name} "
                    f"(status: {application.get_status_display()})"
                ),
                "is_sent": True,
                "sent_at": timezone.now(),
            },
        )
        if was_created:
            created += 1
            logger.info("Reminder created for application %s", application.pk)
    return {"reminders_created": created}
