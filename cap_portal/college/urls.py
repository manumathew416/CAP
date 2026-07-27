from django.urls import path
from . import views

urlpatterns = [

    # 🔐 Auth
    path('login/', views.college_login, name='college_login'),
    path('logout/', views.college_logout, name='college_logout'),

    # 🏠 Dashboard
    path('dashboard/', views.college_dashboard, name='college_dashboard'),

    # 📘 Course
    path('add-course/', views.add_course, name='add_course'),
    path('courses/', views.view_courses, name='view_courses'),

    # 👨‍🎓 Students
    path('students/', views.manage_students, name='manage_students'),

    # 🏫 Admissions
    path('admissions/', views.manage_admissions, name='manage_admissions'),
    path('admission/<int:id>/<str:status>/', views.update_admission, name='update_admission'),

    # 📊 Reports
    path('report/', views.admission_report, name='admission_report'),

    path('change-password/', views.change_password, name='change_password'),

    path('delete-course/<int:id>/', views.delete_course, name='delete_course'),

    path('update-admission/<int:id>/<str:status>/', views.update_admission, name='update_admission'),
]