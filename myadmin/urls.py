from . import views

from django.urls import path
app_name = "myadmin"
urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('donorpage',views.donorpage, name='donorpage'),
   # path('donation/', views.donation, name='donation'),
]
