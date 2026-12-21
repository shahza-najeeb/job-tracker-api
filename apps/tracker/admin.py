from django.contrib import admin

from .models import Company, Interview, JobApplication, Reminder


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ["name", "owner", "location"]
    search_fields = ["name"]


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ["role_title", "company", "owner", "status", "applied_date", "next_follow_up"]
    list_filter = ["status", "work_mode"]
    search_fields = ["role_title", "company__name"]


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ["round_name", "application", "scheduled_at", "outcome"]
    list_filter = ["outcome"]


@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = ["message", "due_date", "is_sent"]
