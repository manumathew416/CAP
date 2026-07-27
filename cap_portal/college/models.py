from django.db import models
from django.contrib.auth.models import User
from student.models import StudentAccount


# 📘 Course Model
class Course(models.Model):
    college = models.ForeignKey(User, on_delete=models.CASCADE)
    course_name = models.CharField(max_length=200)
    total_seats = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.course_name} ({self.college.username})"


# 🏫 Admission Model
class Admission(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]

    student = models.ForeignKey(StudentAccount, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')

    def __str__(self):
        return f"{self.student.name} - {self.course.course_name} - {self.status}"


# ⭐ Preference Model (CoursePreference)
class Preference(models.Model):
    student = models.ForeignKey(StudentAccount, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    priority = models.IntegerField()

    def __str__(self):
        return f"{self.student.name} -> {self.course.course_name} (P{self.priority})"


# 🎓 Allotment Model
class Allotment(models.Model):
    student = models.ForeignKey(StudentAccount, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    allotted_at = models.DateTimeField(auto_now_add=True)
    admission_type = models.CharField(max_length=20, choices=[('Permanent', 'Permanent'), ('Temporary', 'Temporary')], null=True, blank=True)
    is_confirmed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.student.name} -> {self.course.course_name}"