from django.contrib import admin
from .models import DonationCard, Donors

# Register your models here.

admin.site.register(DonationCard)
admin.site.register(Donors)