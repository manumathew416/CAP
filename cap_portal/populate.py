import os
import django
import random
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cap_portal.settings')
django.setup()

from django.contrib.auth.models import User
from adminpanel.models import College, Config
from college.models import Course, Preference
from student.models import StudentAccount, StudentDetails, Payment

def create_sample_data():
    Config.objects.get_or_create(grace_mark=5)
    
    # 1. Create Colleges
    c1_user = User.objects.create_user(username='sbcollege', password='Admin@123')
    c1 = College.objects.create(user=c1_user, college_name='SB College Changanassery', address='Changanassery', phone='1234567890', must_change_password=False)
    
    c2_user = User.objects.create_user(username='cmscollege', password='Admin@123')
    c2 = College.objects.create(user=c2_user, college_name='CMS College Kottayam', address='Kottayam', phone='0987654321', must_change_password=False)

    print("Colleges created.")

    # 2. Create Courses
    course1 = Course.objects.create(college=c1.user, course_name='BSc Computer Science', total_seats=2)
    course2 = Course.objects.create(college=c1.user, course_name='BSc Mathematics', total_seats=5)
    course3 = Course.objects.create(college=c2.user, course_name='BSc Physics', total_seats=3)
    course4 = Course.objects.create(college=c2.user, course_name='BCA', total_seats=1)
    
    print("Courses created.")

    # 3. Create Students
    students_data = [
        {'name': 'John Doe', 'sub3': 90, 'sub4': 85, 'sub5': 95, 'sub6': 92},
        {'name': 'Alice Smith', 'sub3': 80, 'sub4': 80, 'sub5': 85, 'sub6': 82},
        {'name': 'Bob Johnson', 'sub3': 95, 'sub4': 95, 'sub5': 98, 'sub6': 97},
        {'name': 'Eve White', 'sub3': 70, 'sub4': 75, 'sub5': 72, 'sub6': 78},
    ]

    for i, s_data in enumerate(students_data, start=1):
        app_no = f"APP2026100{i}"
        s = StudentAccount.objects.create(
            application_no=app_no,
            password='Password@123',
            name=s_data['name'],
            regno=f"REG{i}00",
            year_passing='2025',
            aadhaar=f"12341234123{i}",
            mobile=f"999999999{i}",
            email=f"{s_data['name'].lower().replace(' ', '')}@example.com",
            dob='2005-01-01',
            category='General',
            has_submitted=True
        )
        
        detail = StudentDetails.objects.create(
            student=s,
            sub3_marks=s_data['sub3'],
            sub4_marks=s_data['sub4'],
            sub5_marks=s_data['sub5'],
            sub6_marks=s_data['sub6']
        )
        detail.calculate_index_mark(5)
        
        # Payment
        Payment.objects.create(student=s, amount=500.0, status='Paid')
        
        # Preferences
        # Bob -> BCA (Only 1 seat)
        # John -> BCA, BSc CS
        # Alice -> BCA, BSc CS
        # Eve -> BSc Physics
        
        if s_data['name'] == 'Bob Johnson':
            Preference.objects.create(student=s, course=course4, priority=1)
        elif s_data['name'] == 'John Doe':
            Preference.objects.create(student=s, course=course4, priority=1)
            Preference.objects.create(student=s, course=course1, priority=2)
        elif s_data['name'] == 'Alice Smith':
            Preference.objects.create(student=s, course=course4, priority=1)
            Preference.objects.create(student=s, course=course1, priority=2)
        elif s_data['name'] == 'Eve White':
            Preference.objects.create(student=s, course=course3, priority=1)

    print("Students and Preferences created.")

if __name__ == '__main__':
    create_sample_data()
