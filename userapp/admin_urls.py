from django.urls import path
from . import admin_views

app_name = 'custom_admin'

urlpatterns = [
    path('admin-login/', admin_views.admin_login, name='admin_login'),
    path('admin-dashboard/', admin_views.admin_dashboard, name='admin_dashboard'),
    path('admin-logout/', admin_views.admin_logout, name='admin_logout'),
] 