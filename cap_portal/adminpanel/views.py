from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.models import User
from django.contrib import messages
import random

from .forms import CollegeForm
from .models import College, Config
from college.models import Course, Admission, Preference, Allotment
from student.models import StudentAccount, StudentDetails, Payment

# 🔐 Admin Login
def admin_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_superuser:
            login(request, user)
            return redirect("admin_dashboard")
        else:
            return render(request, "adminpanel/admin_login.html", {
                "error": "Invalid credentials"
            })

    return render(request, "adminpanel/admin_login.html")

# 🏠 Admin Dashboard
@login_required
def admin_dashboard(request):
    if request.user.is_superuser:
        return render(request, "adminpanel/admin_dashboard.html")
    else:
        return redirect("admin_login")

# 🚪 Logout
def logout(request):
    auth_logout(request)
    return redirect("admin_login")

# 🏫 Add College
@login_required
def add_college(request):
    if not request.user.is_superuser: return redirect("admin_login")
    if request.method == 'POST':
        form = CollegeForm(request.POST)

        if form.is_valid():
            college_name = form.cleaned_data['college_name']
            college_name_clean = college_name.replace(" ", "").lower()
            username = college_name_clean + str(random.randint(100, 999))
            password = college_name_clean + "@123"

            user = User.objects.create_user(
                username=username,
                password=password
            )

            college = form.save(commit=False)
            college.user = user
            college.must_change_password = True
            college.save()

            return render(request, 'adminpanel/college_success.html', {
                'username': username,
                'password': password
            })
    else:
        form = CollegeForm()

    return render(request, 'adminpanel/add_college.html', {'form': form})

# 📋 View Colleges
@login_required
def view_colleges(request):
    if not request.user.is_superuser: return redirect("admin_login")
    colleges = College.objects.all()
    return render(request, 'adminpanel/view_colleges.html', {'colleges': colleges})

# 📘 Course Management
@login_required
def course_management(request):
    if not request.user.is_superuser: return redirect("admin_login")
    courses = Course.objects.all()
    return render(request, "adminpanel/course_management.html", {'courses': courses})

# 👨‍🎓 Student Management
@login_required
def student_management(request):
    if not request.user.is_superuser: return redirect("admin_login")
    students = StudentAccount.objects.all()
    return render(request, "adminpanel/student_management.html", {'students': students})

# 🏫 Allotment
@login_required
def allotment(request):
    if not request.user.is_superuser: return redirect("admin_login")
    allotments = Allotment.objects.all().order_by('-student__studentdetails__index_mark')
    return render(request, "adminpanel/allotment.html", {'allotments': allotments})

@login_required
def run_allotment(request):
    if not request.user.is_superuser: return redirect("admin_login")
    # Clean previous allotments
    Allotment.objects.all().delete()

    students = StudentAccount.objects.filter(has_submitted=True).order_by('-studentdetails__index_mark')
    course_allocations = {c.id: 0 for c in Course.objects.all()}

    for student in students:
        preferences = Preference.objects.filter(student=student).order_by('priority')
        for pref in preferences:
            course = pref.course
            if course_allocations[course.id] < course.total_seats:
                # Allot seat
                Allotment.objects.create(student=student, course=course)
                course_allocations[course.id] += 1
                break

    messages.success(request, "Allotment mapped successfully!")
    return redirect('allotment')