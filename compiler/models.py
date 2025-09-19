from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Submission(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    code = models.TextField()
    language = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} ({self.language})"

class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.subject} - {self.name}"

    class Meta:
        ordering = ['-created_at']

class CodeSubmission(models.Model):
    LANGUAGE_CHOICES = [
        ('html', 'HTML/CSS/JS'),
        ('python', 'Python'),
        ('java', 'Java'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submissions')
    language = models.CharField(max_length=10, choices=LANGUAGE_CHOICES)
    code = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    last_modified = models.DateTimeField(auto_now=True)
    title = models.CharField(max_length=100, default="Untitled")
    
    def __str__(self):
        return f"{self.user.username} - {self.title} ({self.language})"

class CodeExecution(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('error', 'Error'),
        ('timeout', 'Timeout'),
    ]
    
    submission = models.ForeignKey(CodeSubmission, on_delete=models.CASCADE, related_name='executions')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    output = models.TextField(blank=True, null=True)
    error_message = models.TextField(blank=True, null=True)
    execution_time = models.FloatField(null=True, blank=True)  # in seconds
    created_at = models.DateTimeField(auto_now_add=True)
    container_id = models.CharField(max_length=100, blank=True, null=True)
    
    def __str__(self):
        return f"{self.submission.user.username} - {self.submission.language} - {self.status}" 