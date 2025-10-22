import os
import sys
import django

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'userproject.settings')
django.setup()

from django.contrib.auth.models import User
from userapp.models import userdetails

print("=== PostgreSQL Database Check ===")

# Count users
user_count = User.objects.count()
print(f"Total users in database: {user_count}")

# Show recent users
recent_users = User.objects.order_by('-date_joined')[:5]
print(f"\nRecent users:")
for user in recent_users:
    print(f"- {user.username} ({user.email}) - Active: {user.is_active}")

# Check user details
user_details_count = userdetails.objects.count()
print(f"\nTotal user details: {user_details_count}")

print("\n✅ Database is working correctly!")