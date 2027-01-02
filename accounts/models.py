from django.db import models
from .choices import Role
from django.contrib.auth.models import User
# Create your models here.
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE,related_name='profile')
    role = models.CharField(max_length=10, choices=Role.choices)
    is_approved = models.BooleanField(default=False)

    specialization = models.CharField(max_length=100, blank=True)
    hourly_rate = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    bio = models.TextField(blank=True)
    image = models.ImageField(upload_to='profile_images/', blank=True, null=True)

    last_activity = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} - {self.role}'

    @property
    def is_tutor(self):
        return self.role == Role.TUTOR

    @property
    def is_student(self):
        return self.role == Role.STUDENT
   