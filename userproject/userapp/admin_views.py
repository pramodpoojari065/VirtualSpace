from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import HttpResponseForbidden

def is_admin_user(user):
    """Check if user is admin/staff"""
    return user.is_authenticated and user.is_staff

def admin_login(request):
    """Custom admin login page"""
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('/admin/')  # Redirect to default Django admin
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('/admin/')  # Redirect to default Django admin
        else:
            messages.error(request, 'Invalid credentials or insufficient permissions.')
    
    return render(request, 'admin/login.html', {
        'title': 'Admin Login',
        'site_title': 'Admin Login',
        'site_header': 'Admin Login',
    })

@login_required
@user_passes_test(is_admin_user)
def admin_dashboard(request):
    """Redirect to default Django admin"""
    return redirect('/admin/')

def admin_logout(request):
    """Custom admin logout"""
    from django.contrib.auth import logout
    logout(request)
    messages.success(request, 'You have been successfully logged out.')
    return redirect('custom_admin:admin_login') 