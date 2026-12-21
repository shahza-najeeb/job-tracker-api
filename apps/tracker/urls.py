from rest_framework.routers import DefaultRouter

from .views import CompanyViewSet, InterviewViewSet, JobApplicationViewSet, ReminderViewSet

router = DefaultRouter()
router.register("companies", CompanyViewSet, basename="company")
router.register("applications", JobApplicationViewSet, basename="application")
router.register("interviews", InterviewViewSet, basename="interview")
router.register("reminders", ReminderViewSet, basename="reminder")

urlpatterns = router.urls
