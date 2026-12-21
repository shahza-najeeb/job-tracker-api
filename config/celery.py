import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("job_tracker")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "send-due-follow-up-reminders-daily": {
        "task": "apps.tracker.tasks.send_due_reminders",
        "schedule": crontab(hour=9, minute=0),
    },
}
