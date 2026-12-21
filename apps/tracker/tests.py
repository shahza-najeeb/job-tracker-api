from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from apps.tracker.models import Company, JobApplication, Reminder
from apps.tracker.tasks import send_due_reminders

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(username="alice", password="strong-pass-123")


@pytest.fixture
def client(user):
    api = APIClient()
    api.force_authenticate(user=user)
    return api


@pytest.fixture
def company(user):
    return Company.objects.create(owner=user, name="Acme Cloud")


@pytest.mark.django_db
def test_register_and_login():
    api = APIClient()
    response = api.post(
        "/api/auth/register/",
        {"username": "bob", "email": "bob@example.com", "password": "strong-pass-456"},
        format="json",
    )
    assert response.status_code == 201
    token = api.post(
        "/api/auth/token/", {"username": "bob", "password": "strong-pass-456"}, format="json"
    )
    assert token.status_code == 200
    assert "access" in token.data and "refresh" in token.data


@pytest.mark.django_db
def test_unauthenticated_is_rejected():
    assert APIClient().get("/api/applications/").status_code == 401


@pytest.mark.django_db
def test_create_and_filter_application(client, company):
    created = client.post(
        "/api/applications/",
        {"company": company.id, "role_title": "Backend Engineer", "status": "applied"},
        format="json",
    )
    assert created.status_code == 201
    assert created.data["company_name"] == "Acme Cloud"

    listed = client.get("/api/applications/?status=applied")
    assert listed.data["count"] == 1
    assert client.get("/api/applications/?status=offer").data["count"] == 0


@pytest.mark.django_db
def test_users_only_see_their_own_data(client, company):
    other = User.objects.create_user(username="mallory", password="strong-pass-789")
    other_company = Company.objects.create(owner=other, name="Other Co")
    JobApplication.objects.create(owner=other, company=other_company, role_title="Secret Role")
    assert client.get("/api/applications/").data["count"] == 0
    assert client.get("/api/companies/").data["count"] == 1


@pytest.mark.django_db
def test_salary_range_validation(client, company):
    response = client.post(
        "/api/applications/",
        {"company": company.id, "role_title": "X", "salary_min": "90000", "salary_max": "50000"},
        format="json",
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_stats_endpoint(client, user, company):
    JobApplication.objects.create(owner=user, company=company, role_title="A", status="applied")
    JobApplication.objects.create(owner=user, company=company, role_title="B", status="offer")
    response = client.get("/api/applications/stats/")
    assert response.data == {"applied": 1, "offer": 1}


@pytest.mark.django_db
def test_reminder_task_is_idempotent(user, company):
    JobApplication.objects.create(
        owner=user,
        company=company,
        role_title="Backend Engineer",
        status="applied",
        next_follow_up=timezone.localdate() - timedelta(days=1),
    )
    JobApplication.objects.create(
        owner=user, company=company, role_title="Done", status="rejected",
        next_follow_up=timezone.localdate(),
    )
    assert send_due_reminders() == {"reminders_created": 1}
    assert send_due_reminders() == {"reminders_created": 0}  # no duplicates
    assert Reminder.objects.count() == 1
