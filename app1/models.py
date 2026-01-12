from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db import models

class Student(models.Model):
    student_name = models.CharField(max_length=30)
    registration_number = models.IntegerField()
    course = models.CharField(max_length=10)

    def __str__(self):
        return self.student_name

class PasswordResetRequest(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    request_time = models.DateTimeField(default=timezone.now)
    is_reset_allowed = models.BooleanField(default=False)

    def allow_reset(self):
        self.is_reset_allowed = True
        self.save()

    def __str__(self):
        return f"Password reset request for {self.user.username} at {self.request_time}"

class AdminNotification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Notification for {self.user.username} - {self.created_at}"
