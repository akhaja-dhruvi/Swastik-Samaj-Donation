# create_superadmin.py - FIXED VERSION
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'swastikDonation.settings')
django.setup()

from django.contrib.auth.models import Group
# Use get_user_model() to ensure compatibility with custom User models
from django.contrib.auth import get_user_model

# Get the User model dynamically - this will be 'home.User'
User = get_user_model()

try:
    # Create or get super_admin group
    super_admin_group, created = Group.objects.get_or_create(name='super_admin')
    
    # Check if superadmin user already exists
    if not User.objects.filter(username='superadmin').exists():
        # Create superadmin user
        user = User.objects.create_user(
            username='superadmin', 
            password='password123', 
            email='superadmin@example.com',
            is_staff=True,  # Give admin access
            is_superuser=True  # Make it a superuser
        )
        user.groups.add(super_admin_group)
        user.save()
        print('✅ Super admin user created: username=superadmin, password=password123')
    else:
        print('⚠️ Super admin user already exists')
        
except Exception as e:
    print(f'❌ Error creating super admin: {e}')