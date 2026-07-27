from django.contrib import admin
from .models import Course, Admission, Preference, Allotment

admin.site.register(Course)
admin.site.register(Admission)
admin.site.register(Preference)
admin.site.register(Allotment)