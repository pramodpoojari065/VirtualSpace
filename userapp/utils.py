from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
import re

def is_valid_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def send_otp_email(email, otp, user_name=None):
    """Send OTP email to user"""
    subject = 'Email Verification OTP - JobPortal'
    
    context = {
        'otp': otp,
        'user_name': user_name or 'User',
        'expiry_minutes': 15
    }
    
    html_message = render_to_string('otp_email.html', context)
    plain_message = strip_tags(html_message)
    
    try:
        print(f"Attempting to send OTP email to: {email}")
        print(f"From: {settings.EMAIL_HOST_USER}")
        print(f"OTP: {otp}")
        
        send_mail(
            subject,
            plain_message,
            settings.EMAIL_HOST_USER,
            [email],
            html_message=html_message,
            fail_silently=False,
        )
        print(f"OTP email sent successfully to {email}")
        return True
    except Exception as e:
        print(f"Error sending email to {email}: {e}")
        print(f"Email settings: HOST={settings.EMAIL_HOST}, PORT={settings.EMAIL_PORT}, USER={settings.EMAIL_HOST_USER}")
        return False 