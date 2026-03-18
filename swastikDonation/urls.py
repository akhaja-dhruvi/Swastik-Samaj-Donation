from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('home.urls')),
    path('myadmin/', include('myadmin.urls')),
    # AllAuth URLs
    path('accounts/', include('allauth.urls')),
]
