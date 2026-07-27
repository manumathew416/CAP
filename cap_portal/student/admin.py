from django.contrib import admin
from .models import StudentAccount, StudentDetails, Document, Payment

admin.site.register(StudentAccount)
admin.site.register(StudentDetails)
admin.site.register(Document)
admin.site.register(Payment)