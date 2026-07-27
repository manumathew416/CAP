from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.student_login, name='student_login'),
    path('dashboard/', views.student_dashboard, name='student_dashboard'),
    path('register/', views.register, name='register'),
    path('student_details/', views.student_details, name='student_details'),
    path('option_selection/', views.option_selection, name='option_selection'),
    path('document_upload/', views.document_upload, name='document_upload'),
    path('payment/', views.payment, name='payment'),
    path('submit_application/', views.submit_application, name='submit_application'),
    path('allotment_result/', views.allotment_result, name='allotment_result'),
    path('confirm_admission/', views.confirm_admission, name='confirm_admission'),
    path('logout/', views.student_logout,name='student_logout'),
]