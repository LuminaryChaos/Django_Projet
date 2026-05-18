from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone


@shared_task(bind=True, max_retries=3)
def send_booking_confirmation_email(self, reservation_id):
    """Send booking confirmation email to the guest."""
    try:
        from reservations.models import Reservation
        reservation = Reservation.objects.select_related('user', 'room').get(id=reservation_id)
        user = reservation.user
        subject = f'Booking Confirmed – {reservation.reference} | HotelReserve'
        message = f"""
Dear {user.first_name or user.username},

Your booking has been confirmed!

━━━━━━━━━━━━━━━━━━━━━━━━━━━
  BOOKING CONFIRMATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━
Reference:    {reservation.reference}
Room:         {reservation.room.name}
Location:     {reservation.room.location}
Check-in:     {reservation.check_in.strftime('%A, %d %B %Y')}
Check-out:    {reservation.check_out.strftime('%A, %d %B %Y')}
Guests:       {reservation.guests}
Total Paid:   ${reservation.total_price}
━━━━━━━━━━━━━━━━━━━━━━━━━━━

Special Requests: {reservation.special_requests or 'None'}

Please keep this reference number for your records.
We look forward to welcoming you!

Warm regards,
The HotelReserve Team
        """.strip()

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


@shared_task(bind=True, max_retries=3)
def send_reminder_email(self, reservation_id):
    """Send a 24-hour check-in reminder email."""
    try:
        from reservations.models import Reservation
        reservation = Reservation.objects.select_related('user', 'room').get(id=reservation_id)
        if reservation.status != 'confirmed':
            return
        user = reservation.user
        subject = f'Reminder: Check-in Tomorrow – {reservation.reference} | HotelReserve'
        message = f"""
Dear {user.first_name or user.username},

This is a friendly reminder that your stay begins tomorrow!

━━━━━━━━━━━━━━━━━━━━━━━━━━━
  CHECK-IN REMINDER
━━━━━━━━━━━━━━━━━━━━━━━━━━━
Reference:    {reservation.reference}
Room:         {reservation.room.name}
Check-in:     {reservation.check_in.strftime('%A, %d %B %Y')}
Check-out:    {reservation.check_out.strftime('%A, %d %B %Y')}
━━━━━━━━━━━━━━━━━━━━━━━━━━━

We look forward to welcoming you tomorrow!

Warm regards,
The HotelReserve Team
        """.strip()

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        reservation.reminder_sent = True
        reservation.save(update_fields=['reminder_sent'])
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


@shared_task(bind=True, max_retries=3)
def send_cancellation_email(self, reservation_id):
    """Send cancellation notification email."""
    try:
        from reservations.models import Reservation
        reservation = Reservation.objects.select_related('user', 'room').get(id=reservation_id)
        user = reservation.user
        subject = f'Booking Cancelled – {reservation.reference} | HotelReserve'
        message = f"""
Dear {user.first_name or user.username},

Your booking has been cancelled.

━━━━━━━━━━━━━━━━━━━━━━━━━━━
  CANCELLATION NOTICE
━━━━━━━━━━━━━━━━━━━━━━━━━━━
Reference:    {reservation.reference}
Room:         {reservation.room.name}
Check-in:     {reservation.check_in.strftime('%A, %d %B %Y')}
Check-out:    {reservation.check_out.strftime('%A, %d %B %Y')}
Status:       {reservation.get_status_display()}
━━━━━━━━━━━━━━━━━━━━━━━━━━━

If you did not request this cancellation or have any questions,
please contact our support team.

Warm regards,
The HotelReserve Team
        """.strip()

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


@shared_task
def check_and_send_reminders():
    """
    Periodic task (run daily via Celery Beat) that checks for reservations
    with check-in tomorrow and sends reminder emails.
    """
    from reservations.models import Reservation
    tomorrow = (timezone.now() + timezone.timedelta(days=1)).date()
    reservations = Reservation.objects.filter(
        check_in=tomorrow,
        status='confirmed',
        reminder_sent=False,
    )
    for reservation in reservations:
        send_reminder_email.delay(reservation.id)
