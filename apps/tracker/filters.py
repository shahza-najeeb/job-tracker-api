import django_filters

from .models import JobApplication


class JobApplicationFilter(django_filters.FilterSet):
    applied_after = django_filters.DateFilter(field_name="applied_date", lookup_expr="gte")
    applied_before = django_filters.DateFilter(field_name="applied_date", lookup_expr="lte")
    follow_up_due = django_filters.BooleanFilter(method="filter_follow_up_due")

    class Meta:
        model = JobApplication
        fields = ["status", "work_mode", "company", "source"]

    def filter_follow_up_due(self, queryset, name, value):
        from django.utils import timezone

        if value:
            return queryset.filter(
                next_follow_up__lte=timezone.localdate(),
                status__in=["applied", "screening", "interview"],
            )
        return queryset
