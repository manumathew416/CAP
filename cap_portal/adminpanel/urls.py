from django.urls import path
from . import views

urlpatterns = [
    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('add_college/', views.add_college, name='add_college'),
    path('course_management/', views.course_management, name='course_management'),
    path('student_management/', views.student_management, name='student_management'),
    path('allotment/', views.allotment, name='allotment'),
    path('view-colleges/', views.view_colleges, name='view_colleges'),
    path('run-allotment/', views.run_allotment, name='run_allotment'),
    path('logout/', views.logout, name='logout'),
]