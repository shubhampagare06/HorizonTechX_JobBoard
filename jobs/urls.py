from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    ApplicationViewSet, EmployerReportView, JobViewSet, LoginView,
    NotificationViewSet, RegisterCandidateView, RegisterEmployerView, ResumeViewSet,
)
router = DefaultRouter()
router.register("jobs", JobViewSet, basename="job")
router.register("resumes", ResumeViewSet, basename="resume")
router.register("applications", ApplicationViewSet, basename="application")
router.register("notifications", NotificationViewSet, basename="notification")
urlpatterns = [
    path("auth/register/employer/", RegisterEmployerView.as_view()),
    path("auth/register/candidate/", RegisterCandidateView.as_view()),
    path("auth/login/", LoginView.as_view()),
    path("reports/employer/", EmployerReportView.as_view()),
    path("", include(router.urls)),
]