# home/views.py - FIXED VERSION
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from home.models import Donation, User  # ← Import User from YOUR app
from home.forms import UserForm, ProfileEditForm
from myadmin.models import DonationCard as AdminDonationCard, Donors
from home.models import Donation, DonationCard, Payment, Needypeople , Contact, Event, Reminder
from django.http import HttpResponse
import stripe
import random
from django.conf import settings 
from django.core.mail import send_mail
from django.db.models import Sum, Q
from django.utils import timezone
#---------
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import Table
from reportlab.lib import styles
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import TableStyle
from reportlab.platypus import SimpleDocTemplate
from reportlab.platypus import Paragraph
from reportlab.platypus import Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Table
from reportlab.platypus import TableStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import HRFlowable



@login_required
def homepage(request):
    donationcards = AdminDonationCard.objects.all()
    for d in donationcards:
        total = Payment.objects.filter(
            cause=d.title
        ).aggregate(total_amount=Sum('amount'))

        d.collected = total['total_amount'] or 0
    return render(request, 'home.html', {'donationcard' : donationcards})

def loginpage(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password')

    return render(request, 'login.html')


def forgotpass(request):
    if request.method == "POST":
        email=request.POST.get('email',False)
        
        user_otp = request.POST.get('otp',False)
        newpass = request.POST.get('newpass',False)
        newpass_again = request.POST.get('newpass2')
        if email:
            if User.objects.filter(email=email).exists():
                otp = str(random.randint(1000,9999))
                subject = "OTP"
                message = f"Yout OTP is :{otp}"
                from_email= settings.EMAIL_HOST_USER
                recevier_email = [email]
                request.session['forgot_obj'] = {"email": email,"otp": otp}
                send_mail(subject,message,from_email,recevier_email)
                return render(request,'forgot.html',{'ShowOtpField':True,'ShowPassField':False})
            else:
                return HttpResponse('email dosent exists!')
        elif user_otp:
                userobj = request.session.get('forgot_obj')
                if user_otp == userobj['otp']:
                    return render(request,'forgot.html',{'ShowPassField':True,'ShowOtpField':False,'ShowEmailfield':False})
                else:
                    return render(request,'forgot.html',{"err_msg":"Please Enter correct OTP",'ShowPassField':False,'ShowOtpField':True,'ShowEmailfield':False})
                
        elif newpass and newpass_again:
                if newpass == newpass_again:
                    userobj = request.session.get('forgot_obj')
                    user = User.objects.get(email=userobj['email'])
                    user.set_password(newpass)
                    user.save()
                    del request.session['forgot_obj']
                    return redirect("login")
                else:
                    return render(request,'forgot.html',{'ShowPassField':True,'ShowOtpField':False,'ShowEmailfield':False,"err_msg":"Passwords Dose Not Match!"})
    return render(request, 'forgot.html', {'ShowPassField':False,'ShowOtpField':False,'ShowEmailfield':True})            

def register(request):  
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        
        if User.objects.filter(username=username).exists():
            return render(request, 'register.html', {'message' : "User is already exists"})

        # This will now use your custom User model from home.models
        user = User.objects.create_user(username=username, email=email, password=password)
        if user:
            return redirect('login')
        else:
            return HttpResponse("Error in register")
    return render(request, 'register.html')

@login_required
def profilepage(request):
    donations = Payment.objects.filter(email=request.user.email)
     # Total number of donations
    donation_count = donations.count()

    # Total donated amount
    total_donated = donations.aggregate(total=Sum('amount'))['total'] or 0
   

    if request.method == 'POST':
        form = ProfileEditForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = ProfileEditForm(instance=request.user)

    return render(request, 'profile.html', {
        'form': form,
        'donations': donations,
        'total_donated': total_donated,
        'donation_count' : donation_count,
    })

@login_required
def fundraiserpage(request):
    data = DonationCard.objects.all()
    donationcards  = AdminDonationCard.objects.all().order_by('-created_at')
    needypeople = Needypeople.objects.all()
    donor = Donors.objects.all()

    for d in donationcards:
        total = Payment.objects.filter(
            cause=d.title
        ).aggregate(total_amount=Sum('amount'))

        d.collected = total['total_amount'] or 0
            
    
    return render(request, "fundraiser.html", {"donation_cards": data, "donor": donor, 'donationcard' : donationcards, 'needypeople' : needypeople})

@login_required
def aboutpage(request):
    return render(request, 'about.html')


@login_required
def contactpage(request):
    if request.method == "POST":
        name = request.POST['name']
        email = request.POST['email']
        message = request.POST['message']
        Contact.objects.create(name=name,email=email,message=message)
        subject = "Thank you"
        message_text = "Swastik Samaj Donation"
        from_email= settings.EMAIL_HOST_USER
        recevier_email = [email]
        send_mail(subject,message_text,from_email,recevier_email)
        messages.success(request,"Email sent successfully")
        # Use reverse with query parameters instead of direct URL string
        from django.urls import reverse
        return redirect(f"{reverse('home')}?notification=email_sent")
        
    return render(request, 'contact.html')

def logoutpage(request):
    logout(request)
    return redirect('login')


@login_required
def donations_list(request):
    donations = Payment.objects.all()
    new_list = donations.filter(is_needy=False)
    return render(request,'donation.html',{
        'donations':new_list,
    })
    

@login_required    
def confirmationpage(request):
    if request.method == "POST":
        cause = request.POST['cause']
        amount = request.POST['amount']
        return render(request, 'confirmationpage.html', {'cause' : cause, 'amount' : amount})    
    return redirect('home')


@login_required
def needypeople(request):
    needypeople = Needypeople.objects.all()
    filtered_people = []

    for person in needypeople:
        raised_amount = Payment.objects.filter(
            needy_person_id=person.id,
            is_needy=True
        ).aggregate(total=Sum("amount"))["total"] or 0

        person.raised_amount = raised_amount
        person.max_amount = person.amount - raised_amount

        # Only add if still needs money
        if raised_amount < person.amount:
            filtered_people.append(person)

    return render(request, 'needypeople.html', {'needypeople': filtered_people})

@login_required
def donatepage(request, id):
    donationcard = get_object_or_404(AdminDonationCard, id=id)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        cause = request.POST.get('cause')
        amount = request.POST.get('amount')

        if name and email and phone and cause and amount:
            # Create donation record with pending status
            donation = Donation.objects.create(
                user=request.user,
                name=name,
                email=email,
                phone=phone,
                cause=cause,
                amount=int(amount),
                payment_status='Pending'
            )

            # Donation details
            details = f"""
            <b>Donor Name:</b> {donation.name}<br/>
            <b>Email:</b> {donation.email}<br/>
            <b>Phone:</b> {donation.phone}<br/>
            <b>Cause:</b> {donation.get_cause_display()}<br/>
            <b>Amount:</b> ₹{donation.amount}<br/>
            """
            
            # Return a response or redirect
            return HttpResponse(f"Donation successful!<br/>{details}")
    
    return render(request, 'form.html', {'amount' : 500, 'donationcard' : donationcard})

# home/views.py - Add or uncomment this function
@login_required
def dashboard(request):
    donations = Payment.objects.all()
    
    # Total number of donations
    donation_count = donations.count()

    # Total donated amount
    total_donated = donations.aggregate(total=Sum('amount'))['total'] or 0

    # Example logic: 1 donation = 1 life impacted
    lives_impacted = donation_count  

    return render(request, 'dashboard.html', {
        'donations': donations,
        'donation_count': donation_count,
        'total_donated': total_donated,
        'lives_impacted': lives_impacted,
    })
    
    
@login_required
def add_needy_person(request):
    if request.method == "POST":
        name = request.POST.get("needyperson_name")
        amount = request.POST.get("amount")
        proof = request.FILES.get("proof")
        reason = request.POST.get("reason")
        email = request.POST.get("email")
        phone = request.POST.get("phone")

        Needypeople.objects.create(
            needyperson_name=name,
            amount=amount,
            proof=proof,
            reason=reason,
            email=email,
            phone=phone
        )

        messages.success(request, "Needy person added successfully!")
        return redirect("needypeople")  # redirect to same page

    return render(request, "add_needy_people.html")

def donate_needy(request, person_id):
    person = get_object_or_404(Needypeople, id=person_id)

    raised_amount = Payment.objects.filter(
        needy_person_id=person.id,
        is_needy=True
    ).aggregate(total=Sum("amount"))["total"] or 0

    person.raised_amount = raised_amount
    person.max_amount = person.amount - raised_amount

        
    return render(request, 'donate_needy.html', {'person' : person})


#--------------- EVENT ---------------#


@login_required
def event_list(request):
    today = timezone.now().date()
    all_events = Event.objects.all().order_by('start_date')
    
    # Filter events by time period
    past_events = []
    current_events = []
    future_events = []
    
    for event in all_events:
        # Calculate collected amount
        total = Payment.objects.filter(
            event_id=event.id,
            is_event=True
        ).aggregate(Sum('amount'))
        event.collected = total['amount__sum'] or 0
        
        # Categorize by date
        if event.end_date < today:
            past_events.append(event)
        elif event.start_date <= today <= event.end_date:
            current_events.append(event)
        else:
            future_events.append(event)
    
    context = {
        'past_events': past_events,
        'current_events': current_events,
        'future_events': future_events,
        'today': today,
    }
    return render(request, 'event_list.html', context)


@login_required
def get_notify(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    user = request.user
    email = request.user.email
    notify_date = event.start_date
    
    Reminder.objects.create(event=event, user=user, email=email, notify_date=notify_date)
    return redirect("home")

@login_required
def add_events(request):
    if request.method == "POST":
        title = request.POST.get("title")
        description = request.POST.get("description")
        target_amount = request.POST.get("target_amount")
        collected_amount = request.POST.get("collected_amount")
        start_date = request.POST.get("start_date")
        end_date = request.POST.get("end_date")
        image = request.FILES.get("image")
        Event.objects.create(title=title, description=description, target_amount=target_amount, collected_amount=0,start_date=start_date, end_date=end_date, image=image, created_by=request.user)
    return render(request, 'add_events.html')


@login_required
def add_donationCard (request):
     if request.method == "POST":
         image = request.FILES.get("image")
         title = request.POST.get("title")
         description = request.POST.get("description")
         goal = request.POST.get("goal")
         AdminDonationCard.objects.create(image=image,title=title,description=description,goal=goal) 
     return render(request,'add_donationCard.html')       


@login_required
def join_event(request, id):
    event = get_object_or_404(Event, id=id)
    return render(request,'join_event.html', {'event' : event})

   
# payment

stripe.api_key = settings.STRIPE_SECRET_KEY


def stripe_payment_page(request, amount):
    # Ensure amount is an integer
     
    
    context = {
        'amount': amount,
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
    }
    return render(request, 'payment_stripe.html', context)


@login_required
def create_checkout_session(request):
    # Ensure amount is an integer
    if request.method == "POST":
        name = request.POST['name'] 
        email = request.POST['email'] 
        phone = request.POST.get("phone", "")
        amount = int(request.POST['amount']) 
        cause = request.POST.get('cause', "")
        event_name = request.POST.get('event_name', "")
        event_id = request.POST.get('event_id', "")
        needy_person_id = request.POST.get('needy_person_id', "")
        print(needy_person_id)
        user_id = request.user.id
        is_event = False
        is_needy = False
        if event_name:
            is_event = True
        if needy_person_id:
            is_needy = True    
        
    amount = int(amount)
    
    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[{
            'price_data': {
                'currency': 'inr',
                'product_data': {
                    'name': 'Donation Payment',
                },
                'unit_amount': amount * 100,  # INR in paise
            },
            'quantity': 1,
        }],
        metadata={
            'name' : name,
            'email' : email,
            'cause' : cause,
            'phone' : phone,
            'is_event' : str(is_event),
            'event_name' : event_name,
            'event_id' : event_id,
            'user_id' : user_id,
            'is_needy' :is_needy,
            'needy_person_id' : needy_person_id
        },
        mode='payment',
        success_url='http://127.0.0.1:8000/success/?session_id={CHECKOUT_SESSION_ID}',
        cancel_url='http://127.0.0.1:8000/cancel/',
    )
    return redirect(session.url, code=303)



@login_required
def success(request):
    session_id = request.GET.get('session_id')

    if not session_id:
        return HttpResponse("Session ID missing", status=400)

    try:
        session = stripe.checkout.Session.retrieve(session_id)

        # You can get email & amount from the session object
        customer_email = session.customer_details.email
        amount_paid = session.amount_total / 100  # convert paise to INR

        name = session.metadata.get('name')
        email = session.metadata.get('email')
        phone = session.metadata.get('phone')
        cause = session.metadata.get('cause')
        is_event = bool(session.metadata.get('is_event'))
        event_name = session.metadata.get('event_name')
        event_id = session.metadata.get('event_id')
        user_id = session.metadata.get('user_id')
        needy_person_id = session.metadata.get('needy_person_id')
        is_needy = session.metadata.get('is_needy')
        
        
        # Save payment info to DB
        payment = Payment.objects.create(
            email=email,
            name=name,
            cause=cause,
            phone=phone,
            amount=amount_paid,
            is_event=bool(is_event),
            event_name=event_name,
            event_id=event_id,
            user_id=user_id,
            needy_person_id=needy_person_id,
            is_needy=bool(is_needy),
            stripe_session_id=session.id,
            status=session.payment_status
        )

        # Determine notification type based on whether it's an event or regular donation
        notification_type = 'donation'
        if is_event and event_name:
            notification_type = 'event_joined'
        
        return render(request, 'success.html', {
            'email': email,
            'amount': amount_paid,
            'payment_id': payment.id,
            'notification_type': notification_type
        })

    except Exception as e:
        return HttpResponse(f"Failed to retrieve session: {str(e)}", status=500)



@login_required
def cancel(request):
    return render(request, 'cancel.html')



@login_required
def download_receipt(request, payment_id):
    payment = get_object_or_404(
        Payment, id=payment_id, email=request.user.email
    )

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="receipt_{payment.id}.pdf"'

    doc = SimpleDocTemplate(
        response,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40,
    )

    elements = []
    styles = getSampleStyleSheet()

    # Custom Styles
    title_style = styles["Heading1"]
    title_style.alignment = 1  # Center

    normal_center = ParagraphStyle(
        name='Center',
        parent=styles['Normal'],
        alignment=1,
    )

    # Header
    elements.append(Paragraph("DONATION RECEIPT", title_style))
    elements.append(Spacer(1, 10))
    elements.append(HRFlowable(width="100%", thickness=2, color=colors.black))
    elements.append(Spacer(1, 20))

    # Receipt Details Table
    data = [
        ["Receipt ID", str(payment.id)],
        ["Name", payment.name],
        ["Email", payment.email],
        ["Phone", payment.phone or "-"],
        ["Cause", payment.cause or "-"],
        ["Amount", f"₹ {payment.amount}"],
        ["Status", payment.status],
        ["Date", payment.timestamp.strftime("%d-%m-%Y %H:%M")],
    ]

    table = Table(data, colWidths=[150, 330])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.whitesmoke),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),

        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),

        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),

        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 40))

    # Footer
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.grey))
    elements.append(Spacer(1, 10))
    elements.append(Paragraph(
        "Thank you for your generous contribution!",
        normal_center
    ))
    elements.append(Spacer(1, 5))
    elements.append(Paragraph(
        "This is a system-generated receipt and does not require a signature.",
        normal_center
    ))

    doc.build(elements)
    return response



@login_required
def view_receipt(request, payment_id):
    payment = get_object_or_404(Payment, id=payment_id)
    return render(request, 'receipt.html', {'payment': payment})


# Password Reset Views
from django.contrib.auth.views import PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView
from django.urls import reverse_lazy

class CustomPasswordResetView(PasswordResetView):
    template_name = 'password_reset.html'
    email_template_name = 'password_reset_email.html'
    success_url = reverse_lazy('password_reset_done')
    from_email = settings.DEFAULT_FROM_EMAIL

class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'password_reset_done.html'

class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'password_reset_confirm.html'
    success_url = reverse_lazy('password_reset_complete')

class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'password_reset_complete.html'


# Google OAuth Views

@login_required
def google_login(request):
    # This is a placeholder - you need to configure django-allauth
    # or another OAuth provider for actual Google login
    messages.info(request, 'Google OAuth configuration required. Please contact administrator.')
    return redirect('login')
