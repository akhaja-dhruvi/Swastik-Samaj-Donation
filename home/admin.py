from django.contrib import admin
from .models import Donation, Payment,Needypeople, Event, Reminder
from django.contrib.auth import get_user_model

User = get_user_model()

# Register your models here.

admin.site.register(Donation)
admin.site.register(Payment)
admin.site.register(Needypeople)
admin.site.register(User)
admin.site.register(Event)
admin.site.register(Reminder)