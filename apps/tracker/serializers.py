from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Company, Interview, JobApplication, Reminder

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ["id", "name", "website", "location", "notes", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class InterviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Interview
        fields = [
            "id", "application", "round_name", "scheduled_at",
            "interviewer", "meeting_url", "outcome", "notes",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class JobApplicationSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="company.name", read_only=True)
    interviews = InterviewSerializer(many=True, read_only=True)
    is_follow_up_due = serializers.BooleanField(read_only=True)

    class Meta:
        model = JobApplication
        fields = [
            "id", "company", "company_name", "role_title", "job_url", "source",
            "status", "work_mode", "location", "salary_min", "salary_max",
            "salary_currency", "applied_date", "next_follow_up", "resume_version",
            "notes", "is_follow_up_due", "interviews", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_company(self, company):
        if company.owner != self.context["request"].user:
            raise serializers.ValidationError("Company does not belong to you.")
        return company

    def validate(self, attrs):
        salary_min = attrs.get("salary_min", getattr(self.instance, "salary_min", None))
        salary_max = attrs.get("salary_max", getattr(self.instance, "salary_max", None))
        if salary_min is not None and salary_max is not None and salary_min > salary_max:
            raise serializers.ValidationError("salary_min cannot exceed salary_max.")
        return attrs


class ReminderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reminder
        fields = ["id", "application", "due_date", "message", "is_sent", "sent_at", "created_at"]
        read_only_fields = fields
