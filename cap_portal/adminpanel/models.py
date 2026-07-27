from django.db import models
from django.contrib.auth.models import User

class College(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    college_name = models.CharField(max_length=200)
    address = models.TextField()
    phone = models.CharField(max_length=15)
    must_change_password = models.BooleanField(default=True)

    def __str__(self):
        return self.college_name

class Config(models.Model):
    grace_mark = models.FloatField(default=0)

    def __str__(self):
        return f"Grace Mark: {self.grace_mark}"