#!/usr/bin/env python
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'userproject.settings')
django.setup()

from django.contrib.auth.models import User
from userapp.models import userdetails, UserSearchHistory

def check_database():
    print("=== Database Check ===")
    
    # Check Users
    users = User.objects.all()
    print(f"\n📊 Total Users: {users.count()}")
    
    for user in users:
        print(f"  - User ID: {user.id}")
        print(f"    Username: {user.username}")
        print(f"    Email: {user.email}")
        print(f"    First Name: {user.first_name}")
        print(f"    Last Name: {user.last_name}")
        print(f"    Is Active: {user.is_active}")
        print(f"    Date Joined: {user.date_joined}")
        
        # Check User Details
        try:
            user_detail = userdetails.objects.get(user=user)
            print(f"    Address: {user_detail.address}")
            print(f"    LinkedIn: {user_detail.linkedin}")
            print(f"    Facebook: {user_detail.facebook}")
            print(f"    Instagram: {user_detail.instagram}")
            print(f"    Twitter: {user_detail.twitter}")
            print(f"    Time Zone: {user_detail.time_zone}")
            print(f"    Email Verified: {user_detail.email_verified}")
            print(f"    Email OTP: {user_detail.email_otp}")
        except userdetails.DoesNotExist:
            print(f"    ❌ No user details found for {user.username}")
        
        # Check Search History
        search_history = UserSearchHistory.objects.filter(user=user)
        print(f"    Search History Count: {search_history.count()}")
        
        print("  " + "-" * 50)
    
    print("\n✅ Database check completed!")

if __name__ == "__main__":
    check_database()