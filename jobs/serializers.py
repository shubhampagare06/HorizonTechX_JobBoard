from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Application, Candidate, Employer, Job, Notification, Resume
MAX_RESUME_SIZE = 5 * 1024 * 1024  # 5 MB
def check_username_free(value):
    if User.objects.filter(username=value).exists():
        raise serializers.ValidationError("This username is already taken.")
    return value
class EmployerRegisterSerializer(serializers.Serializer):
    username = serializers.CharField(validators=[check_username_free])
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=6)
    company_name = serializers.CharField()
    description = serializers.CharField(required=False, allow_blank=True)
    website = serializers.URLField(required=False, allow_blank=True)
    location = serializers.CharField(required=False, allow_blank=True)
    def create(self, data):
        user = User.objects.create_user(
            username=data.pop("username"),
            email=data.pop("email"),
            password=data.pop("password"),
        )
        return Employer.objects.create(user=user, **data)
class CandidateRegisterSerializer(serializers.Serializer):
    username = serializers.CharField(validators=[check_username_free])
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=6)
    full_name = serializers.CharField()
    phone = serializers.CharField(required=False, allow_blank=True)
    location = serializers.CharField(required=False, allow_blank=True)
    skills = serializers.CharField(required=False, allow_blank=True)
    def create(self, data):
        user = User.objects.create_user(
            username=data.pop("username"),
            email=data.pop("email"),
            password=data.pop("password"),
        )
        return Candidate.objects.create(user=user, **data)
class JobSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="employer.company_name", read_only=True)
    class Meta:
        model = Job
        fields = [
            "id", "title", "description", "location", "job_type",
            "salary_min", "salary_max", "experience_years", "skills",
            "is_active", "created_at", "company_name",
        ]
        read_only_fields = ["created_at"]
    def validate(self, data):
        low = data.get("salary_min")
        high = data.get("salary_max")
        if low and high and low > high:
            raise serializers.ValidationError("salary_min cannot be greater than salary_max.")
        return data
class ResumeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resume
        fields = ["id", "title", "file", "uploaded_at"]
        read_only_fields = ["uploaded_at"]
    def validate_file(self, file):
        if file.size > MAX_RESUME_SIZE:
            raise serializers.ValidationError("File too large. Maximum size is 5 MB.")
        return file
class ApplicationSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source="job.title", read_only=True)
    company_name = serializers.CharField(source="job.employer.company_name", read_only=True)
    candidate_name = serializers.CharField(source="candidate.full_name", read_only=True)
    resume_file = serializers.FileField(source="resume.file", read_only=True)
    class Meta:
        model = Application
        fields = [
            "id", "job", "job_title", "company_name", "candidate_name",
            "resume", "resume_file", "cover_letter", "status", "applied_at",
        ]
class ApplySerializer(serializers.Serializer):
    resume = serializers.PrimaryKeyRelatedField(queryset=Resume.objects.all())
    cover_letter = serializers.CharField(required=False, allow_blank=True)
class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "message", "is_read", "created_at"]