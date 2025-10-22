from django.urls import path
from jobpostdata import views
from django.shortcuts import redirect

app_name = 'jobpostdata'

def redirect_to_jobs(request):
    return redirect('jobpostdata:jobdetails')

urlpatterns = [
    path('', redirect_to_jobs, name='job_home'),  # Redirect /jobpost/ to /jobpost/jobdetails/
    path('jobdetails/', views.jobdetails, name='jobdetails'),
    path('job_display/<int:pk>/', views.job_display, name='job_display'),
    path('apply/<int:pk>/', views.applyuserapp, name='apply'),
    path('appliedjobs/', views.appliedjobs, name='appliedjobs'),
    path('application_detail/<int:pk>/', views.application_detail, name='application_detail'),
    
    # Job Application OTP URLs
    path('verify-job-otp/<int:application_id>/', views.verify_job_otp, name='verify_job_otp'),
    path('resend-job-otp/<int:application_id>/', views.resend_job_otp, name='resend_job_otp'),
    path('validate-job-email/', views.validate_job_email, name='validate_job_email'),
    path('download-application/<int:application_id>/', views.download_application_pdf, name='download_application_pdf'),
    path('thankyou/<int:application_id>/', views.thankyou, name='thankyou'),
]