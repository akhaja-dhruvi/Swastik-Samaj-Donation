import os
import django
from datetime import date
from django.core.mail import send_mail

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "swastikDonation.settings")
django.setup()

from home.models import Reminder

today = date.today()

reminders = Reminder.objects.filter(notify_date=today, is_sent=False)


for r in reminders:
    print(r.event.title)
    send_mail(
        "Reminder",
        f"""
            Reminder For {r.event.title}
        """,
        "jaganibhargav30@gmail.com",
        [r.email],
        fail_silently=False,
    )

    r.is_sent = True
    r.save()