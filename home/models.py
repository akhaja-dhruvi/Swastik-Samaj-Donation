from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class User(AbstractUser):
    phone = models.CharField(max_length=10, blank=True)
    address = models.TextField(blank=True)
    state = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    age = models.PositiveIntegerField(blank=True, null=True)
    gender = models.CharField(max_length=1, choices=[('M', 'Male'), ('F', 'Female'), ('O', 'Other')], blank=True)
    is_member = models.BooleanField(default=False)

    def __str__(self):
        return self.username

class Donation(models.Model):

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=10)
    cause = models.CharField(max_length=100, default="Other")
    amount = models.IntegerField()
    payment_method = models.CharField(max_length=50, default='Razorpay')
    payment_status = models.CharField(max_length=20, default='Pending')
    razorpay_order_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.amount}"
    
class DonationCard(models.Model):
    
    image = models.ImageField(upload_to='donationCards', null=True, blank=True)



class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()

    target_amount = models.DecimalField(max_digits=12, decimal_places=2)
    collected_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    start_date = models.DateField()
    end_date = models.DateField()

    image = models.ImageField(upload_to='events/', null=True, blank=True)

    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

    def is_expired(self):
        return timezone.now().date() > self.end_date

class Payment(models.Model):
    email = models.EmailField()
    name = models.CharField(max_length=50, default="")
    cause = models.CharField(max_length=50, default="")
    phone = models.CharField(max_length=15, default="")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    stripe_session_id = models.CharField(max_length=255)
    status = models.CharField(max_length=20)
    timestamp = models.DateTimeField(auto_now_add=True)
    is_event = models.BooleanField(default=False)
    event_name =models.CharField(max_length=50, default="")
    event_id = models.CharField(max_length=50, default="")
    user_id = models.CharField(max_length=50, default="")
    is_needy = models.BooleanField(default=False)
    needy_person_id = models.CharField(max_length=10, default="")
    def __str__(self):
        return f"{self.email} - ₹{self.amount} - {self.status}"

class Needypeople(models.Model):
    needyperson_name = models.CharField(max_length=20)
    amount = models.PositiveIntegerField()
    proof = models.ImageField(upload_to='needypeople', null= True, blank=True)
    reason = models.TextField()
    email = models.EmailField(default="")
    phone = models.CharField(max_length=10, default="")

class Contact(models.Model):
    name = models.CharField(max_length=10)
    email = models.EmailField()
    message = models.TextField() 




class Reminder(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    email = models.EmailField()
    notify_date = models.DateField()
    is_sent = models.BooleanField(default=False)
