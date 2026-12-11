from django.contrib.auth import authenticate
from django.db.models import Count, Q
from rest_framework import mixins, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Application, Job, Notification, Resume
from .notifications import notify_candidate_status_change, notify_employer_new_application
from .permissions import IsCandidate, IsEmployer
from .serializers import (
    ApplicationSerializer, ApplySerializer, CandidateRegisterSerializer,
    EmployerRegisterSerializer, JobSerializer, NotificationSerializer, ResumeSerializer,
)
# ---------- Auth ----------

class RegisterEmployerView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = EmployerRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        employer = serializer.save()
        token, _ = Token.objects.get_or_create(user=employer.user)
        return Response({"token": token.key, "role": "employer"}, status=201)


class RegisterCandidateView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = CandidateRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        candidate = serializer.save()
        token, _ = Token.objects.get_or_create(user=candidate.user)
        return Response({"token": token.key, "role": "candidate"}, status=201)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        user = authenticate(
            username=request.data.get("username"),
            password=request.data.get("password"),
        )
        if user is None:
            return Response({"error": "Invalid username or password."}, status=400)

        token, _ = Token.objects.get_or_create(user=user)
        if hasattr(user, "employer"):
            role = "employer"
        elif hasattr(user, "candidate"):
            role = "candidate"
        else:
            role = "admin"
        return Response({"token": token.key, "role": role})


# ---------- Jobs ----------

class JobViewSet(viewsets.ModelViewSet):
    serializer_class = JobSerializer

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [AllowAny()]
        if self.action == "apply":
            return [IsCandidate()]
        return [IsEmployer()]  # create, update, delete, mine

    def get_queryset(self):
        # Employers can only edit/delete their own jobs
        if self.action in ["update", "partial_update", "destroy", "mine"]:
            return Job.objects.filter(employer__user=self.request.user)

        # Public job search with filters
        jobs = Job.objects.filter(is_active=True).select_related("employer")
        params = self.request.query_params

        search = params.get("search")
        if search:
            jobs = jobs.filter(
                Q(title__icontains=search)
                | Q(description__icontains=search)
                | Q(skills__icontains=search)
            )
        if params.get("location"):
            jobs = jobs.filter(location__icontains=params["location"])
        if params.get("job_type"):
            jobs = jobs.filter(job_type=params["job_type"])
        if params.get("company"):
            jobs = jobs.filter(employer__company_name__icontains=params["company"])
        if params.get("min_salary"):
            jobs = jobs.filter(salary_max__gte=params["min_salary"])
        if params.get("max_experience"):
            jobs = jobs.filter(experience_years__lte=params["max_experience"])
        return jobs

    def perform_create(self, serializer):
        serializer.save(employer=self.request.user.employer)

    @action(detail=False, methods=["get"])
    def mine(self, request):
        """All jobs posted by the logged-in employer (including inactive ones)."""
        jobs = self.get_queryset()
        return Response(JobSerializer(jobs, many=True).data)

    @action(detail=True, methods=["post"])
    def apply(self, request, pk=None):
        """Candidate applies to this job."""
        job = self.get_object()
        candidate = request.user.candidate

        serializer = ApplySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        resume = serializer.validated_data["resume"]

        if resume.candidate != candidate:
            return Response({"error": "You can only use your own resume."}, status=400)
        if Application.objects.filter(job=job, candidate=candidate).exists():
            return Response({"error": "You already applied to this job."}, status=400)

        application = Application.objects.create(
            job=job,
            candidate=candidate,
            resume=resume,
            cover_letter=serializer.validated_data.get("cover_letter", ""),
        )
        notify_employer_new_application(application)
        return Response(ApplicationSerializer(application).data, status=201)


# ---------- Resumes ----------

class ResumeViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = ResumeSerializer
    permission_classes = [IsCandidate]
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        return Resume.objects.filter(candidate=self.request.user.candidate)

    def perform_create(self, serializer):
        serializer.save(candidate=self.request.user.candidate)


# ---------- Applications ----------

class ApplicationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ApplicationSerializer

    def get_permissions(self):
        if self.action == "update_status":
            return [IsEmployer()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if hasattr(user, "employer"):
            applications = Application.objects.filter(job__employer=user.employer)
        elif hasattr(user, "candidate"):
            applications = Application.objects.filter(candidate=user.candidate)
        else:
            return Application.objects.none()

        params = self.request.query_params
        if params.get("status"):
            applications = applications.filter(status=params["status"])
        if params.get("job"):
            applications = applications.filter(job_id=params["job"])
        return applications.select_related("job", "candidate", "resume")

    @action(detail=True, methods=["patch"], url_path="status")
    def update_status(self, request, pk=None):
        """Employer changes the status of an application."""
        application = self.get_object()
        new_status = request.data.get("status")

        valid_statuses = [choice[0] for choice in Application.STATUS_CHOICES]
        if new_status not in valid_statuses:
            return Response({"error": f"Status must be one of {valid_statuses}"}, status=400)

        application.status = new_status
        application.save()
        notify_candidate_status_change(application)
        return Response(ApplicationSerializer(application).data)


# ---------- Notifications ----------

class NotificationViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @action(detail=True, methods=["post"])
    def read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response({"message": "Marked as read."})

# ---------- Reports (optional feature) ----------
class EmployerReportView(APIView):
    permission_classes = [IsEmployer]
    def get(self, request):
        employer = request.user.employer
        jobs = Job.objects.filter(employer=employer)
        applications = Application.objects.filter(job__employer=employer)
        by_status = applications.values("status").annotate(count=Count("id"))
        per_job = jobs.annotate(total_applications=Count("applications")).values(
            "id", "title", "total_applications"
        )
        return Response({
            "total_jobs": jobs.count(),
            "active_jobs": jobs.filter(is_active=True).count(),
            "total_applications": applications.count(),
            "applications_by_status": list(by_status),
            "applications_per_job": list(per_job),
        })