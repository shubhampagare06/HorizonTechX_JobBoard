from django.core.mail import send_mail
from .models import Notification
def send_notification(user, subject, message):
    """Saves a notification in the database and also sends an email."""
    Notification.objects.create(user=user, message=message)
    if user.email:
        send_mail(subject, message, None, [user.email], fail_silently=True)
def notify_employer_new_application(application):
    employer_user = application.job.employer.user
    message = f"{application.candidate.full_name} applied for '{application.job.title}'."
    send_notification(employer_user, "New job application", message)
def notify_candidate_status_change(application):
    candidate_user = application.candidate.user
    message = (
        f"Your application for '{application.job.title}' "
        f"is now: {application.get_status_display()}."
    )
    send_notification(candidate_user, "Application status updated", message)