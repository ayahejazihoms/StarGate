from django.db import models
from users.models import User

class SupportTicket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    subject = models.CharField(max_length=100)
    message = models.TextField()
    method = models.CharField(max_length=20, choices=[
        ('email', 'Email'),
        ('chat', 'Live Chat'),
    ])
    status = models.CharField(max_length=20, choices=[
        ('open', 'Open'),
        ('closed', 'Closed'),
    ])
    created_at = models.DateTimeField(auto_now_add=True)

class FAQ(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    category = models.CharField(max_length=50, blank=True)

class PolicyDocument(models.Model):
    title = models.CharField(max_length=100)
    version = models.CharField(max_length=10)
    published_date = models.DateField()
    content = models.TextField()
    file = models.FileField(upload_to='policies/', blank=True, null=True)

class AssistantMessage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    sender = models.CharField(max_length=10, choices=[
        ('user', 'User'),
        ('assistant', 'Assistant'),
    ])
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
