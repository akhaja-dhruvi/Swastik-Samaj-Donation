from django.db import models

# Create your models here.

class DonationCard(models.Model):
    image = models.ImageField(upload_to="donationcard", null=True, blank=True)
    title = models.CharField(max_length=10)
    description = models.TextField()
    goal = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)    
    collected_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)



class Donors(models.Model):
    donor_name = models.CharField(max_length=10)
    donation_type = models.TextField()
    amount = models.PositiveIntegerField()
    reason = models.CharField(max_length=30)


