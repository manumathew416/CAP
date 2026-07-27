from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
import random

from college.models import Course, Preference, Allotment
from adminpanel.models import Config
from .models import StudentAccount, StudentDetails, Payment, Document


# 🔢 Generate Application Number
def generate_application_no():
    return "APP2026" + str(random.randint(1000, 9999))


# 🧾 REGISTER
def register(request):
    if request.method == "POST":
        name = request.POST.get("name")
        regno = request.POST.get("regno")
        year = request.POST.get("year_passing")
        aadhaar = request.POST.get("aadhar")
        aadhaar2 = request.POST.get("aadhaar2")
        password = request.POST.get("password")
        cpassword = request.POST.get("cpassword")
        mobile = request.POST.get("mobile")
        email = request.POST.get("email")
        dob = request.POST.get("dob")
        category = request.POST.get("category")

        if aadhaar != aadhaar2:
            messages.error(request, "Aadhaar numbers do not match")
            return redirect("register")

        if password != cpassword:
            messages.error(request, "Passwords do not match")
            return redirect("register")

        app_no = generate_application_no()

        StudentAccount.objects.create(
            application_no=app_no,
            password=password,
            name=name,
            regno=regno,
            year_passing=year,
            aadhaar=aadhaar,
            mobile=mobile,
            email=email,
            dob=dob,
            category=category
        )

        # 📧 Email
        if email:
            try:
                send_mail(
                    subject="CAP Registration Successful",
                    message=f"Your Application No: {app_no}\nPassword: {password}",
                    from_email=settings.EMAIL_HOST_USER,
                    recipient_list=[email],
                    fail_silently=True,
                )
            except:
                pass

        return render(request, "student/register_success.html", {
            "app_no": app_no,
            "password": password
        })

    return render(request, "student/student_register.html")


# 🔐 LOGIN
def student_login(request):
    if request.method == "POST":
        app_no = request.POST.get("application_no")
        password = request.POST.get("password")

        try:
            student = StudentAccount.objects.get(application_no=app_no, password=password)
            request.session["student_id"] = student.id
            return redirect("student_dashboard")
        except StudentAccount.DoesNotExist:
            messages.error(request, "Invalid credentials")

    return render(request, "student/student_login.html")


# 🚪 LOGOUT
def student_logout(request):
    request.session.flush()
    return redirect("student_login")


# 📊 DASHBOARD
def student_dashboard(request):
    if "student_id" not in request.session:
        return redirect("student_login")

    student = StudentAccount.objects.get(id=request.session["student_id"])
    details = StudentDetails.objects.filter(student=student).first()

    return render(request, "student/student_dashboard.html", {
        "student": student,
        "details": details
    })


# 🧾 STUDENT DETAILS
def student_details(request):
    if "student_id" not in request.session:
        return redirect("student_login")

    student = StudentAccount.objects.get(id=request.session["student_id"])
    details = StudentDetails.objects.filter(student=student).first()

    if request.method == "POST":

        required_fields = [
            "nation", "religion", "community", "sex", "fname", "income", "ews",
            "p_house", "p_place", "p_state", "p_district", "p_pin",
            "per_house", "per_place", "per_state", "per_district", "per_pin",
            "bonus_certificate", "bonus_exservicemen", "bonus_sports",
            "sub1_marks", "sub1_max", "sub2_marks", "sub2_max",
            "sub3_marks", "sub3_max", "sub4_marks", "sub4_max",
            "sub5_marks", "sub5_max", "sub6_marks", "sub6_max",
        ]

        for field in required_fields:
            if not request.POST.get(field):
                messages.error(request, f"{field} is required")
                return redirect("student_details")

        data = {}
        for field in required_fields + ["stream", "no_of_chances"]:
            val = request.POST.get(field)
            data[field] = val if val != "" else None

        obj, created = StudentDetails.objects.update_or_create(
            student=student,
            defaults=data
        )

        # ✅ INDEX MARK
        config = Config.objects.first()
        grace_mark = config.grace_mark if config else 0
        obj.calculate_index_mark(grace_mark)

        messages.success(request, "Details saved successfully")

        return redirect("option_selection")

    return render(request, "student/student_details.html", {
        "student": student,
        "details": details
    })


# 🎯 OPTION SELECTION
def option_selection(request):
    if "student_id" not in request.session:
        return redirect("student_login")

    student = StudentAccount.objects.get(id=request.session["student_id"])
    courses = Course.objects.all()

    # ✅ JS-friendly data
    course_data = []
    for c in courses:
        course_data.append({
            "id": c.id,
            "name": c.course_name,
            "college": c.college.username,
        })

    if request.method == "POST":
        course_id = request.POST.get("course_id")

        if not course_id:
            messages.error(request, "Please select a course")
            return redirect("option_selection")

        course = Course.objects.get(id=course_id)

        if Preference.objects.filter(student=student, course=course).exists():
            messages.error(request, "Course already selected!")
        else:
            priority = Preference.objects.filter(student=student).count() + 1

            Preference.objects.create(
                student=student,
                course=course,
                priority=priority
            )

            messages.success(request, "Option added successfully!")

        return redirect("option_selection")

    options = Preference.objects.filter(student=student).order_by("priority")

    return render(request, "student/option_selection.html", {
        "courses": courses,
        "options": options,
        "course_data": course_data
    })


# 💳 PAYMENT (🔥 FIXED)
def payment(request):
    if "student_id" not in request.session:
        return redirect("student_login")

    student = StudentAccount.objects.get(id=request.session["student_id"])

    # ✅ Count options
    option_count = Preference.objects.filter(student=student).count()

    base_fee = 250
    option_fee = option_count * 50
    total_amount = base_fee + option_fee

    payment = Payment.objects.filter(student=student).first()

    if request.method == "POST":

        # 🔥 FIX HERE (NO DUPLICATE ERROR)
        Payment.objects.update_or_create(
            student=student,
            defaults={
                "amount": total_amount,
                "status": "Paid"
            }
        )

        messages.success(request, "Payment successful!")
        return redirect("document_upload")

    return render(request, "student/payment.html", {
        "payment": payment,
        "option_count": option_count,
        "option_fee": option_fee,
        "total_amount": total_amount
    })


# 📄 DOCUMENT UPLOAD
# 📄 DOCUMENT UPLOAD (✅ FULL FIXED)
# 📄 DOCUMENT UPLOAD (ALL OPTIONS SHOWN)
def document_upload(request):
    if "student_id" not in request.session:
        return redirect("student_login")

    student = StudentAccount.objects.get(id=request.session["student_id"])
    details = StudentDetails.objects.filter(student=student).first()

    if request.method == "POST":
        # Always required documents
        required_docs = {
            "photo_file": "Photo",
            "sslc_file": "SSLC Certificate",
            "plus2_file": "Plus2 Certificate",
            "aadhaar_file": "Aadhaar Card"
        }

        # Grace mark certificate
        if details and (details.bonus_certificate == "Yes" or 
                details.bonus_exservicemen == "Yes" or
                details.bonus_sports == "Yes"):
            pass

        # Reservation / fee concession
        if details and (details.community not in ["General", None] or details.ews == "Yes"):
            required_docs["caste_file"] = "Caste Certificate"
            required_docs["income_file"] = "Income Certificate"

        # Save uploaded files
        for field_name, doc_name in required_docs.items():
            file = request.FILES.get(field_name)
            if file:
                Document.objects.update_or_create(
                    student=student,
                    document_name=doc_name,
                    defaults={"file": file}
                )

        messages.success(request, "Documents uploaded successfully!")
        return redirect("document_upload")

    # GET request: show uploaded documents
    docs = Document.objects.filter(student=student)

    return render(request, "student/document_upload.html", {
        "docs": docs,
        "details": details
    })

# 📤 SUBMIT APPLICATION
def submit_application(request):
    if "student_id" not in request.session:
        return redirect("student_login")

    student = StudentAccount.objects.get(id=request.session["student_id"])

    if request.method == "POST":
        payment = Payment.objects.filter(student=student).first()

        if not payment:
            messages.error(request, "Please complete the payment first.")
            return redirect("student_dashboard")

        student.has_submitted = True
        student.save()

        messages.success(request, "Application submitted successfully!")
        return redirect("student_dashboard")

    return render(request, "student/submit_application.html", {"student": student})


# 📢 ALLOTMENT RESULT
def allotment_result(request):
    if "student_id" not in request.session:
        return redirect("student_login")

    student = StudentAccount.objects.get(id=request.session["student_id"])
    allotment = Allotment.objects.filter(student=student).first()

    return render(request, "student/allotment_result.html", {"allotment": allotment})


# ✅ CONFIRM ADMISSION
def confirm_admission(request):
    if "student_id" not in request.session:
        return redirect("student_login")

    student = StudentAccount.objects.get(id=request.session["student_id"])
    allotment = Allotment.objects.filter(student=student).first()

    if request.method == "POST":
        admission_type = request.POST.get("admission_type")
        allotment.admission_type = admission_type
        allotment.save()

        messages.success(request, "Admission confirmed successfully!")
        return redirect("allotment_result")

    return render(request, "student/confirm_admission.html", {"allotment": allotment})

from django.http import HttpResponse
from django.template.loader import render_to_string
import pdfkit  # or use xhtml2pdf / weasyprint

def download_final_form(request):
    if "student_id" not in request.session:
        return redirect("student_login")

    student = StudentAccount.objects.get(id=request.session["student_id"])
    details = StudentDetails.objects.filter(student=student).first()
    student_docs = Document.objects.filter(student=student)

    html = render_to_string("student/submit_application.html", {
        "student": student,
        "details": details,
        "student_docs": student_docs,
    })

    # Generate PDF using pdfkit
    pdf = pdfkit.from_string(html, False)

    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{student.application_no}_form.pdf"'
    return response