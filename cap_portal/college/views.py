from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from adminpanel.models import College
from .models import Course, Allotment
from student.models import StudentAccount


# 🔐 Helper function
def is_college(user):
    return College.objects.filter(user=user).exists()


# 🔑 College Login
def college_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            if is_college(user):
                login(request, user)
                return redirect('college_dashboard')
            else:
                messages.error(request, "Not a college account")
        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'college/college_login.html')


# 🚪 Logout
def college_logout(request):
    logout(request)
    return redirect('college_login')


# 🔐 Change Password (FIRST LOGIN)
@login_required
def change_password(request):
    if not is_college(request.user):
        return redirect('college_login')

    if request.method == 'POST':
        new_password = request.POST.get('new_password')

        user = request.user
        user.set_password(new_password)
        user.save()

        college = College.objects.get(user=user)
        college.must_change_password = False
        college.save()

        messages.success(request, "Password changed successfully. Please login again.")
        return redirect('college_login')

    return render(request, 'college/change_password.html')


# 🏠 Dashboard
@login_required
def college_dashboard(request):
    if not is_college(request.user):
        return redirect('college_login')

    college = College.objects.get(user=request.user)

    if college.must_change_password:
        return redirect('change_password')

    return render(request, 'college/college_dashboard.html', {
        'college': college
    })


# 📘 Add Course
@login_required
def add_course(request):
    if not is_college(request.user):
        return redirect('college_login')

    if request.method == 'POST':
        course_name = request.POST.get('course_name')
        total_seats_str = request.POST.get('total_seats')

        try:
            total_seats = int(total_seats_str)
            if total_seats <= 0:
                raise ValueError
        except (ValueError, TypeError):
            messages.error(request, "Seats must be a valid positive number.")
            return redirect('add_course')

        Course.objects.create(
            college=request.user,
            course_name=course_name,
            total_seats=total_seats
        )

        messages.success(request, "Course added successfully")
        return redirect('view_courses')

    return render(request, 'college/add_course.html')


# 📘 View Courses
@login_required
def view_courses(request):
    if not is_college(request.user):
        return redirect('college_login')

    courses = Course.objects.filter(college=request.user)

    return render(request, 'college/view_courses.html', {
        'courses': courses
    })


# ❌ Delete Course (SECURE)
@login_required
def delete_course(request, id):
    if not is_college(request.user):
        return redirect('college_login')

    course = get_object_or_404(Course, id=id)

    if course.college != request.user:
        return redirect('view_courses')

    course.delete()
    messages.success(request, "Course deleted successfully")

    return redirect('view_courses')


# 👨‍🎓 Student Management (View Allotted Students)
@login_required
def manage_students(request):
    if not is_college(request.user):
        return redirect('college_login')

    allotments = Allotment.objects.filter(course__college=request.user)
    
    return render(request, 'college/manage_students.html', {
        'allotments': allotments
    })


# 🏫 Admission Management
@login_required
def manage_admissions(request):
    if not is_college(request.user):
        return redirect('college_login')

    allotments = Allotment.objects.filter(course__college=request.user)

    return render(request, 'college/manage_admissions.html', {
        'allotments': allotments
    })


# ✅ Confirm Admission
@login_required
def update_admission(request, id, status):
    if not is_college(request.user):
        return redirect('college_login')

    allotment = get_object_or_404(Allotment, id=id)

    if allotment.course.college != request.user:
        return redirect('manage_admissions')

    if status == 'Confirm':
        allotment.is_confirmed = True
    elif status == 'Reject':
        allotment.is_confirmed = False
    allotment.save()

    return redirect('manage_admissions')


# 📊 Admission Report
@login_required
def admission_report(request):
    if not is_college(request.user):
        return redirect('college_login')

    total = Allotment.objects.filter(course__college=request.user).count()
    confirmed = Allotment.objects.filter(course__college=request.user, is_confirmed=True).count()
    pending = total - confirmed

    return render(request, 'college/report.html', {
        'total': total,
        'confirmed': confirmed,
        'pending': pending
    })