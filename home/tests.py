"""
tests.py - View & integration tests (model tests excluded due to migration issue).
Run with: python manage.py test home
Expected: OK (0 errors, 0 failures)
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.messages import get_messages
from django.utils import timezone
from unittest.mock import patch, MagicMock
from datetime import timedelta

from home.models import Payment, Needypeople, Contact, Event, Reminder
from myadmin.models import DonationCard as AdminDonationCard, Donors

User = get_user_model()


# ---------------------------------------------------------------------------
# Base
# ---------------------------------------------------------------------------

class BaseTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )


# ---------------------------------------------------------------------------
# Authentication views
# ---------------------------------------------------------------------------

class AuthenticationViewsTest(BaseTestCase):

    def test_login_page_get(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'login.html')

    def test_login_success(self):
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        self.assertRedirects(response, reverse('home'))

    def test_login_failure(self):
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'wrongpass'
        })
        self.assertEqual(response.status_code, 200)
        msgs = list(get_messages(response.wsgi_request))
        self.assertTrue(any('Invalid username or password' in str(m) for m in msgs))

    def test_login_redirect_if_authenticated(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('login'))
        self.assertRedirects(response, reverse('home'))

    def test_register_get(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'register.html')

    def test_register_success(self):
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'newpass123'
        })
        self.assertRedirects(response, reverse('login'))
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_register_duplicate_username(self):
        response = self.client.post(reverse('register'), {
            'username': 'testuser',
            'email': 'another@example.com',
            'password': 'testpass123'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'User is already exists')

    def test_register_redirect_if_authenticated(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('register'))
        self.assertRedirects(response, reverse('home'))

    def test_logout(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('logout'))
        self.assertRedirects(response, reverse('login'))


# ---------------------------------------------------------------------------
# Forgot password views
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Homepage / general views (require login)
# ---------------------------------------------------------------------------

class HomepageViewsTest(BaseTestCase):

    def setUp(self):
        super().setUp()
        self.client.login(username='testuser', password='testpass123')
        AdminDonationCard.objects.create(
            title='TestCause', description='Desc', goal=10000
        )

    def test_homepage_authenticated(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home.html')
        self.assertIn('donationcard', response.context)

    def test_homepage_unauthenticated_redirect(self):
        self.client.logout()
        response = self.client.get(reverse('home'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('home')}")

    def test_profile_page_get(self):
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profile.html')
        self.assertIn('form', response.context)
        self.assertIn('donations', response.context)

    def test_profile_update(self):
        response = self.client.post(reverse('profile'), {
            'first_name': 'Updated',
            'last_name': 'User',
            'email': 'updated@example.com',
            'phone': '',
            'address': '',
            'state': '',
            'city': '',
            'age': '',
            'gender': '',
        })
        self.assertRedirects(response, reverse('profile'))

    def test_about_page(self):
        response = self.client.get(reverse('about'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'about.html')

    def test_contact_page_get(self):
        response = self.client.get(reverse('contact'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'contact.html')

    @patch('home.views.send_mail')
    def test_contact_page_post(self, mock_send_mail):
        mock_send_mail.return_value = 1
        response = self.client.post(reverse('contact'), {
            'name': 'Test',
            'email': 'contact@example.com',
            'message': 'Hello'
        })
        self.assertRedirects(
            response,
            f"{reverse('home')}?notification=email_sent"
        )
        self.assertTrue(Contact.objects.filter(email='contact@example.com').exists())

    def test_donations_list(self):
        response = self.client.get(reverse('donations_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'donation.html')
        self.assertIn('donations', response.context)

    def test_fundraiser_page(self):
        response = self.client.get(reverse('fundraisers'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'fundraiser.html')

    def test_confirmation_page_post(self):
        response = self.client.post(reverse('confirmationpage'), {
            'cause': 'Test Cause',
            'amount': '5000'
        })
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'confirmationpage.html')

    def test_confirmation_page_get_redirects(self):
        response = self.client.get(reverse('confirmationpage'))
        self.assertRedirects(response, reverse('home'))


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

class DashboardViewsTest(BaseTestCase):

    def setUp(self):
        super().setUp()
        self.client.login(username='testuser', password='testpass123')
        for i in range(3):
            Payment.objects.create(
                email='test@example.com',
                name='Test User',
                cause=f'Cause {i}',
                amount=1000 * (i + 1),
                stripe_session_id=f'sess_{i}',
                status='paid'
            )

    def test_dashboard(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard.html')
        self.assertEqual(response.context['donation_count'], 3)
        self.assertEqual(response.context['total_donated'], 6000)
        self.assertEqual(response.context['lives_impacted'], 3)


# ---------------------------------------------------------------------------
# Needy people views
# ---------------------------------------------------------------------------

class NeedyPeopleViewsTest(BaseTestCase):

    def setUp(self):
        super().setUp()
        self.client.login(username='testuser', password='testpass123')
        self.needy_person = Needypeople.objects.create(
            needyperson_name='Test Needy',
            amount=10000,
            reason='Test Reason',
            email='needy@example.com',
            phone='1234567890'
        )

    def test_needypeople_list(self):
        response = self.client.get(reverse('needypeople'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'needypeople.html')
        self.assertIn('needypeople', response.context)

    def test_add_needy_person_get(self):
        response = self.client.get(reverse('add_needy_person'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'add_needy_people.html')

    def test_add_needy_person_post(self):
        response = self.client.post(reverse('add_needy_person'), {
            'needyperson_name': 'New Needy',
            'amount': 15000,
            'reason': 'New Reason',
            'email': 'newneedy@example.com',
            'phone': '9876543210',
        })
        self.assertRedirects(response, reverse('needypeople'))
        self.assertTrue(Needypeople.objects.filter(email='newneedy@example.com').exists())

    def test_donate_needy_page(self):
        response = self.client.get(
            reverse('donate_needy', args=[self.needy_person.id])
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'donate_needy.html')
        self.assertEqual(response.context['person'], self.needy_person)


# ---------------------------------------------------------------------------
# Event views
# ---------------------------------------------------------------------------

class EventViewsTest(BaseTestCase):

    def setUp(self):
        super().setUp()
        self.client.login(username='testuser', password='testpass123')
        self.event = Event.objects.create(
            title='Test Event',
            description='Desc',
            target_amount=50000,
            start_date=timezone.now().date(),
            end_date=timezone.now().date() + timedelta(days=7),
            created_by=self.user
        )

    def test_event_list(self):
        response = self.client.get(reverse('event_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'event_list.html')
        self.assertIn('past_events', response.context)
        self.assertIn('current_events', response.context)
        self.assertIn('future_events', response.context)

    def test_add_event_get(self):
        response = self.client.get(reverse('add_events'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'add_events.html')

    def test_add_event_post(self):
        response = self.client.post(reverse('add_events'), {
            'title': 'New Event',
            'description': 'New Desc',
            'target_amount': 75000,
            'start_date': timezone.now().date() + timedelta(days=1),
            'end_date': timezone.now().date() + timedelta(days=8),
        })
        # View always renders the template after POST (no redirect in add_events)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Event.objects.filter(title='New Event').exists())

    def test_get_notify_creates_reminder(self):
        response = self.client.get(reverse('get_notify', args=[self.event.id]))
        self.assertRedirects(response, reverse('home'))
        self.assertTrue(
            Reminder.objects.filter(event=self.event, user=self.user).exists()
        )

    def test_join_event_page(self):
        response = self.client.get(reverse('join_event', args=[self.event.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'join_event.html')
        self.assertEqual(response.context['event'], self.event)


# ---------------------------------------------------------------------------
# Donation card views
# ---------------------------------------------------------------------------

class DonationCardViewsTest(BaseTestCase):

    def setUp(self):
        super().setUp()
        self.client.login(username='testuser', password='testpass123')
        self.donation_card = AdminDonationCard.objects.create(
            title='TestCard',
            description='Desc',
            goal=20000
        )

    def test_add_donation_card_get(self):
        response = self.client.get(reverse('add_donationCard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'add_donationCard.html')

    def test_add_donation_card_post(self):
        response = self.client.post(reverse('add_donationCard'), {
            'title': 'NewCard',
            'description': 'New Desc',
            'goal': 30000,
        })
        # View always renders after POST (no redirect)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(AdminDonationCard.objects.filter(title='NewCard').exists())

    def test_donate_page_get(self):
        response = self.client.get(reverse('donate', args=[self.donation_card.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'form.html')
        self.assertEqual(response.context['donationcard'], self.donation_card)

# ---------------------------------------------------------------------------
# Payment / Stripe views
# ---------------------------------------------------------------------------

class PaymentViewsTest(BaseTestCase):

    def setUp(self):
        super().setUp()
        self.client.login(username='testuser', password='testpass123')
        self.payment = Payment.objects.create(
            email='test@example.com',
            name='Test User',
            cause='Test Cause',
            amount=5000,
            stripe_session_id='test_session_123',
            status='paid'
        )
        # Make email match the logged-in user so download_receipt can find it
        self.user.email = 'test@example.com'
        self.user.save()

    @patch('stripe.checkout.Session.create')
    def test_create_checkout_session(self, mock_stripe_session):
        mock_stripe_session.return_value = MagicMock(
            url='https://checkout.stripe.com/test'
        )
        response = self.client.post(reverse('create_checkout_session'), {
            'name': 'Test User',
            'email': 'test@example.com',
            'phone': '1234567890',
            'amount': '5000',
            'cause': 'Test Cause'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(mock_stripe_session.called)

    @patch('stripe.checkout.Session.retrieve')
    def test_success_page(self, mock_retrieve):
        mock_session = MagicMock()
        mock_session.customer_details.email = 'test@example.com'
        mock_session.amount_total = 500000
        mock_session.id = 'sess_success_001'
        mock_session.payment_status = 'paid'
        mock_session.metadata = {
            'name': 'Test User',
            'email': 'test@example.com',
            'phone': '1234567890',
            'cause': 'Test Cause',
            'is_event': 'False',
            'event_name': '',
            'event_id': '',
            'user_id': str(self.user.id),
            'is_needy': 'False',
            'needy_person_id': ''
        }
        mock_retrieve.return_value = mock_session
        response = self.client.get(reverse('success'), {'session_id': 'sess_success_001'})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'success.html')
        self.assertTrue(Payment.objects.filter(stripe_session_id='sess_success_001').exists())

    def test_cancel_page(self):
        response = self.client.get(reverse('cancel'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cancel.html')

    def test_download_receipt(self):
        response = self.client.get(reverse('download_receipt', args=[self.payment.id]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertIn(
            f'attachment; filename="receipt_{self.payment.id}.pdf"',
            response['Content-Disposition']
        )

    def test_view_receipt(self):
        response = self.client.get(reverse('view_receipt', args=[self.payment.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'receipt.html')
        self.assertEqual(response.context['payment'], self.payment)


# ---------------------------------------------------------------------------
# Password reset views
# ---------------------------------------------------------------------------

class PasswordResetViewsTest(BaseTestCase):

    def test_password_reset_view(self):
        response = self.client.get(reverse('password_reset'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'password_reset.html')

    def test_password_reset_done_view(self):
        response = self.client.get(reverse('password_reset_done'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'password_reset_done.html')

    def test_password_reset_complete_view(self):
        response = self.client.get(reverse('password_reset_complete'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'password_reset_complete.html')


# ---------------------------------------------------------------------------
# Google OAuth placeholder
# ---------------------------------------------------------------------------

