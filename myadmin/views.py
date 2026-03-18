from django.shortcuts import render
from django.http import HttpResponse
from .models import Donors

# Create your views here.

def dashboard(request):
    return render(request, 'dashboard.html')

def donorpage (request):
    data = Donors.objects.all()
    return render (request ,'donorpage.html', {"data":data})
# def donate(request):
#     return render(request, 'donation.html')

