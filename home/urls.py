from django.urls import path
from home import views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.loginpage, name='login'),
    path('home/', views.homepage, name='home'),
    path('register/', views.register, name='register'),
    path('logout/', views.logoutpage, name='logout'),
    path('profile/', views.profilepage, name='profile'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('donations_list', views.donations_list, name='donations_list'),
    path('fundraisers/', views.fundraiserpage, name='fundraisers'),
    path('about/', views.aboutpage, name='about'),
    path('contact/', views.contactpage, name='contact'),
    path('needypeople/', views.needypeople, name='needypeople'),
    path('donate-needy/<int:person_id>/', views.donate_needy, name='donate_needy'),
    path('add-needy-person/', views.add_needy_person, name='add_needy_person'),
    path('form/',views.donatepage, name='form'),
    path('donate/<int:id>/',views.donatepage, name='donate'),
    path('events/', views.event_list, name='event_list'),
    path('add-events/', views.add_events, name='add_events'),
    path('join_event/<int:id>/',views.join_event, name='join_event'),
    path('add-donationcard/',views.add_donationCard, name='add_donationCard'),
    path('confirmationpage/',views.confirmationpage, name='confirmationpage'),
    path('stripe/<int:amount>/', views.stripe_payment_page, name='stripe_page'),
    path('stripe/create-checkout-session/', views.create_checkout_session, name='create_checkout_session'),
    path('success/', views.success, name="success"),
    path('cancel/', views.cancel, name="cancel"),
    path('receipt/<int:payment_id>/', views.download_receipt, name='download_receipt'),
    path('view-receipt/<int:payment_id>/', views.view_receipt, name='view_receipt'),
    path('get_notify/<int:event_id>/', views.get_notify, name='get_notify'),
    
    # Password Reset URLs
    path('forgotpass/', views.forgotpass, name='forgotpass'),
    path('password-reset/', views.CustomPasswordResetView.as_view(), name='password_reset'),
    path('password-reset/done/', views.CustomPasswordResetDoneView.as_view(), name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', views.CustomPasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('password-reset-complete/', views.CustomPasswordResetCompleteView.as_view(), name='password_reset_complete'),
    
    # Google OAuth
    path('google-login/', views.google_login, name='google_login'),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
