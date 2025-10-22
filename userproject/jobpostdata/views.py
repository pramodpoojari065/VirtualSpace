from django.shortcuts import render, redirect, get_object_or_404
from jobpostdata.models import Jobdata, applyjobs
from django.contrib.auth.decorators import login_required
from jobpostdata.forms import applyuser
from django.contrib import messages
from django.http import JsonResponse, HttpResponse, Http404
from userapp.utils import is_valid_email, send_otp_email
import json
from django.template.loader import get_template
from django.conf import settings
import os

# Try to import WeasyPrint for PDF generation, fallback to HTML if not available
try:
    from weasyprint import HTML, CSS
    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False

@login_required(login_url='userapp:login')   
def jobdetails(request):
    jobs = Jobdata.objects.all()
    return render(request, "jobpost/jobdetails.html", {"jobs": jobs})

def job_display(request, pk):
    details = get_object_or_404(Jobdata, pk=pk)
    return render(request, 'jobpostdata/Jobdata_detail.html', {'details': details})

@login_required(login_url='userapp:login')
def applyuserapp(request, pk):
    job = get_object_or_404(Jobdata, pk=pk)
    
    # Check if user has already applied for this job
    existing_application = applyjobs.objects.filter(user=request.user, jobtitle=job).first()
    if existing_application:
        return render(request, 'applyjob_form.html', {"form": None, "job": job, "already_applied": True})
    
    if request.method == 'POST':
        form = applyuser(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.jobtitle = job
            
            # Generate and send OTP for email verification
            otp = application.generate_otp()
            if send_otp_email(application.email, otp, application.first_name):
                application.save()
                messages.success(request, 'Application submitted! Please verify your email with OTP.')
                return redirect('jobpostdata:verify_job_otp', application_id=application.id)
            else:
                messages.error(request, 'Failed to send OTP. Please try again.')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = applyuser()
    
    return render(request, 'applyjob_form.html', {"form": form, "job": job})

@login_required(login_url='userapp:login')
def verify_job_otp(request, application_id):
    print('verify_job_otp called with application_id:', application_id)
    """Verify OTP for job application"""
    try:
        application = applyjobs.objects.get(id=application_id, user=request.user, email_verified=False)
        print('Application found:', application)
    except applyjobs.DoesNotExist:
        print('Application not found or already verified')
        messages.error(request, 'Invalid application or already verified.')
        return redirect('jobpostdata:jobdetails')

    if request.method == "POST":
        otp = request.POST.get('otp')
        print('POST received, OTP:', otp)
        if otp:
            if application.verify_otp(otp):
                print('OTP verified, redirecting to thankyou')
                messages.success(request, 'Email verified successfully! Your application has been submitted.')
                return redirect('jobpostdata:thankyou', application_id=application.id)
            else:
                print('Invalid or expired OTP')
                messages.error(request, 'Invalid or expired OTP. Please try again.')
        else:
            print('No OTP entered')
            messages.error(request, 'Please enter the OTP.')
    else:
        print('GET request to verify_job_otp')
    return render(request, "verify_job_otp.html", {"application": application})

@login_required(login_url='userapp:login')
def resend_job_otp(request, application_id):
    """Resend OTP for job application"""
    try:
        application = applyjobs.objects.get(id=application_id, user=request.user, email_verified=False)
    except applyjobs.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Invalid application.'})

    # Generate new OTP
    otp = application.generate_otp()
    if send_otp_email(application.email, otp, application.first_name):
        return JsonResponse({'success': True, 'message': 'OTP sent successfully!'})
    else:
        return JsonResponse({'success': False, 'message': 'Failed to send OTP.'})

def validate_job_email(request):
    """Validate email format for job application via AJAX"""
    if request.method == "POST":
        data = json.loads(request.body)
        email = data.get('email', '')
        
        if not email:
            return JsonResponse({'valid': False, 'message': 'Email is required.'})
        
        if not is_valid_email(email):
            return JsonResponse({'valid': False, 'message': 'Invalid email format.'})
        
        return JsonResponse({'valid': True, 'message': 'Email is valid.'})

@login_required(login_url='userapp:login')
def appliedjobs(request):
    userjobs = applyjobs.objects.filter(user=request.user).select_related('jobtitle').order_by('-application_date')
    return render(request, "appliedjobs.html", {"userjobs": userjobs})

@login_required(login_url='userapp:login')
def application_detail(request, pk):
    application = get_object_or_404(applyjobs, pk=pk, user=request.user)
    return render(request, "application_detail.html", {"application": application})

@login_required(login_url='userapp:login')
def thankyou(request, application_id):
    application = get_object_or_404(applyjobs, pk=application_id, user=request.user)
    return render(request, 'ty.html', {'application': application})

def render_to_pdf(template_src, context_dict={}):
    """Render template to PDF using WeasyPrint if available, otherwise return HTML"""
    template = get_template(template_src)
    html = template.render(context_dict)
    
    if WEASYPRINT_AVAILABLE:
        try:
            # Create PDF using WeasyPrint
            pdf = HTML(string=html).write_pdf()
            response = HttpResponse(pdf, content_type='application/pdf')
            
            # Force download with specific filename and encoding
            filename = f"job_application_{context_dict.get('application', {}).id if context_dict.get('application') else 'unknown'}.pdf"
            response['Content-Disposition'] = f'attachment; filename="{filename}"; filename*=UTF-8\'\'{filename}'
            response['Content-Length'] = len(pdf)
            
            # Prevent browser from displaying inline
            response['Cache-Control'] = 'no-cache, no-store, must-revalidate, private'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'
            response['X-Content-Type-Options'] = 'nosniff'
            
            return response
        except Exception as e:
            # If PDF generation fails, fall back to HTML
            print(f"PDF generation failed: {e}")
            response = HttpResponse(content_type='text/html')
            response.write(html)
            return response
    else:
        # Fallback to HTML if WeasyPrint is not available
        response = HttpResponse(content_type='text/html')
        response.write(html)
        return response


def download_application_pdf(request, application_id):
    """Download job application as PDF"""
    try:
        application = get_object_or_404(applyjobs, pk=application_id)
        
        # Check if user has permission to download this application
        if not request.user.is_staff and application.user != request.user:
            messages.error(request, 'You do not have permission to download this application.')
            return redirect('jobpostdata:appliedjobs')
        
        context = {'application': application}
        return render_to_pdf('application_pdf.html', context)
        
    except Exception as e:
        messages.error(request, f'Error generating PDF: {str(e)}')
        return redirect('jobpostdata:application_detail', pk=application_id)


