from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User
from userapp.models import  userdetails
from django.utils import timezone
import random


# Create your models here.
class Jobdata(models.Model):
    
    job_title = models.CharField(max_length=100)
    description = models.CharField(max_length=2000)
    company = models.CharField(max_length=100)
    posted_on = models.DateTimeField(default=timezone.now)
    location = models.CharField(max_length=100)
    salary = models.IntegerField()
    type = models.CharField(max_length=100)
    country = models.CharField(max_length=100, default='India')
    state = models.CharField(max_length=100, default='Karnataka')
    
    def __str__(self) -> str:
        return self.job_title
    
    

class applyjobs(models.Model):
    EDUCATION_CHOICES = [
        ('high_school', 'High School'),
        ('diploma', 'Diploma'),
        ('bachelor', 'Bachelor\'s Degree'),
        ('master', 'Master\'s Degree'),
        ('phd', 'PhD'),
        ('other', 'Other'),
    ]
    
    EXPERIENCE_CHOICES = [
        ('fresher', 'Fresher'),
        ('1-2', '1-2 years'),
        ('3-5', '3-5 years'),
        ('5-10', '5-10 years'),
        ('10+', '10+ years'),
    ]

    NOTICE_PERIOD_CHOICES = [
        ("immediate", "Immediate"),
        ("1-month", "1 Month"),
        ("2-months", "2 Months"),
        ("3-months", "3 Months"),
        ("more-than-3-months", "More than 3 Months"),
    ]
    
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    jobtitle = models.ForeignKey(Jobdata,on_delete=models.CASCADE)
    
    # Personal Information
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(max_length=500, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=10, blank=True)
    
    # Professional Information
    current_company = models.CharField(max_length=100, blank=True)
    current_position = models.CharField(max_length=100, blank=True)
    experience_years = models.CharField(max_length=10, choices=EXPERIENCE_CHOICES, default='fresher')
    expected_salary = models.IntegerField(null=True, blank=True)
    notice_period = models.CharField(max_length=50, blank=True, choices=NOTICE_PERIOD_CHOICES)
    
    # Education Details (structured)
    MASTERS_DEGREE_CHOICES = [
        ("msc", "M.Sc"),
        ("ma", "M.A"),
        ("mcom", "M.Com"),
        ("mba", "MBA"),
        ("mca", "MCA"),
        ("other", "Other"),
    ]
    BACHELORS_DEGREE_CHOICES = [
        ("bsc", "B.Sc"),
        ("ba", "B.A"),
        ("bcom", "B.Com"),
        ("be", "B.E"),
        ("btech", "B.Tech"),
        ("bca", "BCA"),
        ("other", "Other"),
    ]
    PUC_STREAM_CHOICES = [
        ("science", "Science"),
        ("commerce", "Commerce"),
        ("arts", "Arts"),
        ("other", "Other"),
    ]
    SSLC_BOARD_CHOICES = [
        ("state", "State Board"),
        ("cbse", "CBSE"),
        ("icse", "ICSE"),
        ("other", "Other"),
    ]

    masters_degree = models.CharField(max_length=50, choices=MASTERS_DEGREE_CHOICES, null=True, blank=True)
    masters_college = models.CharField(max_length=100, null=True, blank=True)
    masters_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    bachelors_degree = models.CharField(max_length=50, choices=BACHELORS_DEGREE_CHOICES, null=True, blank=True)
    bachelors_college = models.CharField(max_length=100, null=True, blank=True)
    bachelors_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    puc_stream = models.CharField(max_length=50, choices=PUC_STREAM_CHOICES, null=True, blank=True)
    puc_college = models.CharField(max_length=100, null=True, blank=True)
    puc_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    sslc_board = models.CharField(max_length=50, choices=SSLC_BOARD_CHOICES, null=True, blank=True)
    sslc_school = models.CharField(max_length=100, null=True, blank=True)
    sslc_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    # Skills and Additional Information
    skills = models.TextField(max_length=1000, blank=True)
    certifications = models.TextField(max_length=500, blank=True)
    languages_known = models.CharField(max_length=200, blank=True)
    
    # Documents
    resume = models.FileField(upload_to='resume/', blank=True)
    cover_letter = models.FileField(upload_to='cover_letters/', blank=True)
    portfolio = models.FileField(upload_to='portfolios/', blank=True)
    certificates = models.FileField(upload_to='certificates/', blank=True)
    
    # Application Status
    application_date = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('reviewed', 'Reviewed'),
        ('shortlisted', 'Shortlisted'),
        ('interviewed', 'Interviewed'),
        ('selected', 'Selected'),
        ('rejected', 'Rejected'),
    ], default='pending')
    
    # Email Verification for Job Application
    email_verified = models.BooleanField(default=False)
    email_otp = models.CharField(max_length=6, blank=True, null=True)
    otp_created_at = models.DateTimeField(null=True, blank=True)
    otp_verified = models.BooleanField(default=False)
    
    # Additional Notes
    notes = models.TextField(max_length=1000, blank=True)
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.jobtitle.job_title}"
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def generate_otp(self):
        """Generate a 6-digit OTP for email verification"""
        self.email_otp = str(random.randint(100000, 999999))
        self.otp_created_at = timezone.now()
        self.otp_verified = False
        self.save()
        return self.email_otp

    def verify_otp(self, otp):
        """Verify the OTP and mark email as verified if correct"""
        if self.email_otp == otp and self.otp_created_at:
            # Check if OTP is not expired (15 minutes)
            if timezone.now() - self.otp_created_at < timezone.timedelta(minutes=15):
                self.otp_verified = True
                self.email_verified = True
                self.save()
                return True
        return False
    
    class Meta:
        verbose_name_plural = "Job Applications"
    
 