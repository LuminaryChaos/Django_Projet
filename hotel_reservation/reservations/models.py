import uuid
from django.db import models
from django.contrib.auth.models import User
from rooms.models import Room, RoomAddOn


class Reservation(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
    ]

    reference = models.CharField(max_length=20, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reservations')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='reservations')
    check_in = models.DateField()
    check_out = models.DateField()
    guests = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    special_requests = models.TextField(blank=True)
    admin_notes = models.TextField(blank=True)
    reminder_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Reservation {self.reference} – {self.user.username} @ {self.room.name}'

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = 'HR' + uuid.uuid4().hex[:8].upper()
        super().save(*args, **kwargs)

    @property
    def num_nights(self):
        return (self.check_out - self.check_in).days

    @property
    def is_upcoming(self):
        from django.utils import timezone
        return self.check_in >= timezone.now().date() and self.status == 'confirmed'

    @property
    def can_review(self):
        from django.utils import timezone
        return self.status == 'completed' or (
            self.status == 'confirmed' and self.check_out < timezone.now().date()
        )

    def calculate_total(self):
        nights = self.num_nights
        room_cost = self.room.price_per_night * nights
        addon_cost = sum(
            sel.add_on.price * sel.quantity
            for sel in self.add_on_selections.all()
        )
        return room_cost + addon_cost


class AddOnSelection(models.Model):
    reservation = models.ForeignKey(
        Reservation, on_delete=models.CASCADE, related_name='add_on_selections'
    )
    add_on = models.ForeignKey(RoomAddOn, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f'{self.add_on.name} x{self.quantity} for {self.reservation.reference}'

    @property
    def subtotal(self):
        return self.add_on.price * self.quantity


class Payment(models.Model):
    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    PAYMENT_METHOD = [
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
        ('paypal', 'PayPal'),
        ('bank_transfer', 'Bank Transfer'),
    ]

    reservation = models.OneToOneField(
        Reservation, on_delete=models.CASCADE, related_name='payment'
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    method = models.CharField(max_length=20, choices=PAYMENT_METHOD, default='credit_card')
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    transaction_id = models.CharField(max_length=100, blank=True)
    cardholder_name = models.CharField(max_length=200, blank=True)
    card_last_four = models.CharField(max_length=4, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Payment for {self.reservation.reference} – {self.status}'

    def save(self, *args, **kwargs):
        if not self.transaction_id:
            self.transaction_id = 'TXN' + uuid.uuid4().hex[:12].upper()
        super().save(*args, **kwargs)
