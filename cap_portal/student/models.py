from django.db import models


# 🧾 STEP 1: Student Account (Registration)
class StudentAccount(models.Model):
    application_no = models.CharField(max_length=20, unique=True)
    password = models.CharField(max_length=100)

    name = models.CharField(max_length=200)
    regno = models.CharField(max_length=50)
    year_passing = models.CharField(max_length=10)

    aadhaar = models.CharField(max_length=20)

    mobile = models.CharField(max_length=15)
    email = models.EmailField(null=True, blank=True)  # ✅ keep optional to avoid migration error

    dob = models.DateField()
    category = models.CharField(max_length=50)

    has_submitted = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.application_no} - {self.name}"


# 🧾 STEP 2: Student Details (Personal + Academic)
class StudentDetails(models.Model):
    student = models.OneToOneField(StudentAccount, on_delete=models.CASCADE)

    # 👤 Personal Info
    religion = models.CharField(max_length=50, blank=True, null=True)
    community = models.CharField(max_length=50, blank=True, null=True)
    sex = models.CharField(max_length=10, blank=True, null=True)
    fname = models.CharField(max_length=200, blank=True, null=True)
    nation = models.CharField(max_length=50, default="Indian")

    income = models.FloatField(blank=True, null=True)
    ews = models.CharField(max_length=10, blank=True, null=True)

    # 🏠 Present Address
    p_house = models.CharField(max_length=200, blank=True, null=True)
    p_place = models.CharField(max_length=200, blank=True, null=True)
    p_state = models.CharField(max_length=100, blank=True, null=True)
    p_district = models.CharField(max_length=100, blank=True, null=True)
    p_pin = models.CharField(max_length=10, blank=True, null=True)

    # 🏡 Permanent Address
    per_house = models.CharField(max_length=200, blank=True, null=True)
    per_place = models.CharField(max_length=200, blank=True, null=True)
    per_state = models.CharField(max_length=100, blank=True, null=True)
    per_district = models.CharField(max_length=100, blank=True, null=True)
    per_pin = models.CharField(max_length=10, blank=True, null=True)

    # 📞 Contact
    mobile2 = models.CharField(max_length=15, blank=True, null=True)

    # 🎯 Bonus Marks
    bonus_certificate = models.CharField(max_length=10, blank=True, null=True)
    bonus_exservicemen = models.CharField(max_length=10, blank=True, null=True)
    bonus_sports = models.CharField(max_length=10, blank=True, null=True)

    # 🎓 Academic Info
    stream = models.CharField(max_length=50, blank=True, null=True)
    no_of_chances = models.CharField(max_length=10, blank=True, null=True)

    # 📊 Marks
    sub1_marks = models.FloatField(blank=True, null=True)
    sub1_max = models.FloatField(blank=True, null=True)

    sub2_marks = models.FloatField(blank=True, null=True)
    sub2_max = models.FloatField(blank=True, null=True)

    sub3_marks = models.FloatField(blank=True, null=True)
    sub3_max = models.FloatField(blank=True, null=True)

    sub4_marks = models.FloatField(blank=True, null=True)
    sub4_max = models.FloatField(blank=True, null=True)

    sub5_marks = models.FloatField(blank=True, null=True)
    sub5_max = models.FloatField(blank=True, null=True)

    sub6_marks = models.FloatField(blank=True, null=True)
    sub6_max = models.FloatField(blank=True, null=True)

    index_mark = models.FloatField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    used_grace_mark = models.BooleanField(default=False)

    def calculate_index_mark(self, grace_mark=0):
        def to_float(val):
            try:
                return float(val)
            except:
                return 0
        marks = [
            to_float(self.sub3_marks),
            to_float(self.sub4_marks),
            to_float(self.sub5_marks),
            to_float(self.sub6_marks)
            ]
        self.index_mark = sum(marks) + float(grace_mark or 0)
        self.save()
        return self.index_mark

    def __str__(self):
        return f"{self.student.application_no} - Details"


class Document(models.Model):
    student = models.ForeignKey(StudentAccount, on_delete=models.CASCADE)
    document_name = models.CharField(max_length=100)
    file = models.FileField(upload_to='documents/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.application_no} - {self.document_name}"


class Payment(models.Model):
    student = models.OneToOneField(StudentAccount, on_delete=models.CASCADE)
    amount = models.FloatField(default=500.0)
    status = models.CharField(max_length=20, default='Paid')
    paid_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.application_no} - {self.status}"