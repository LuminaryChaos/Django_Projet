from django import forms
from django.utils import timezone
from rooms.models import RoomAddOn


class BookingStep1Form(forms.Form):
    check_in = forms.DateField(
        label='Check-in Date',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date', 'id': 'id_check_in'})
    )
    check_out = forms.DateField(
        label='Check-out Date',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date', 'id': 'id_check_out'})
    )
    guests = forms.IntegerField(
        label='Number of Guests',
        min_value=1,
        max_value=50,
        initial=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'id': 'id_guests'})
    )
    add_ons = forms.ModelMultipleChoiceField(
        queryset=RoomAddOn.objects.filter(is_active=True),
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'addon-checkbox'}),
        label='Optional Add-ons'
    )
    add_on_quantities = forms.CharField(
        required=False,
        widget=forms.HiddenInput(),
        label=''
    )

    def __init__(self, room=None, *args, **kwargs):
        self.room = room
        super().__init__(*args, **kwargs)
        if room:
            self.fields['add_ons'].queryset = room.add_ons.filter(is_active=True)

    def clean(self):
        cleaned = super().clean()
        check_in = cleaned.get('check_in')
        check_out = cleaned.get('check_out')
        guests = cleaned.get('guests')
        today = timezone.now().date()

        if check_in and check_in < today:
            self.add_error('check_in', 'Check-in date cannot be in the past.')
        if check_in and check_out:
            if check_out <= check_in:
                self.add_error('check_out', 'Check-out must be after check-in.')
        if self.room and guests and guests > self.room.capacity:
            self.add_error('guests', f'Maximum capacity is {self.room.capacity} guests.')

        # Availability check
        if check_in and check_out and self.room:
            from reservations.models import Reservation
            conflict = Reservation.objects.filter(
                room=self.room,
                status__in=['pending', 'confirmed'],
                check_in__lt=check_out,
                check_out__gt=check_in,
            ).exists()
            if conflict:
                raise forms.ValidationError(
                    'Sorry, this room is not available for the selected dates. '
                    'Please choose different dates.'
                )
        return cleaned


class BookingStep2Form(forms.Form):
    special_requests = forms.CharField(
        required=False,
        label='Special Requests',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Any special requests, dietary requirements, or accessibility needs?'
        })
    )
    agree_terms = forms.BooleanField(
        required=True,
        label='I agree to the Terms & Conditions and Cancellation Policy',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'id_agree_terms'})
    )


class BookingStep3PaymentForm(forms.Form):
    PAYMENT_METHOD_CHOICES = [
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
        ('paypal', 'PayPal'),
        ('bank_transfer', 'Bank Transfer'),
    ]

    payment_method = forms.ChoiceField(
        choices=PAYMENT_METHOD_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'})
    )
    cardholder_name = forms.CharField(
        max_length=200,
        required=False,
        label='Cardholder Name',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Name as on card'})
    )
    card_number = forms.CharField(
        max_length=19,
        required=False,
        label='Card Number',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '1234 5678 9012 3456',
            'id': 'id_card_number',
            'maxlength': '19'
        })
    )
    expiry = forms.CharField(
        max_length=5,
        required=False,
        label='Expiry Date',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'MM/YY',
            'id': 'id_expiry',
            'maxlength': '5'
        })
    )
    cvv = forms.CharField(
        max_length=4,
        required=False,
        label='CVV',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '•••',
            'id': 'id_cvv',
            'maxlength': '4'
        })
    )
    paypal_email = forms.EmailField(
        required=False,
        label='PayPal Email',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com', 'id': 'id_paypal_email'})
    )
    bank_account = forms.CharField(
        max_length=34,
        required=False,
        label='Bank Account Number',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 123456789', 'id': 'id_bank_account'})
    )
    bank_routing = forms.CharField(
        max_length=9,
        required=False,
        label='Routing Number',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 021000021', 'id': 'id_bank_routing'})
    )

    def clean(self):
        cleaned = super().clean()
        method = cleaned.get('payment_method')

        if method in ('credit_card', 'debit_card'):
            if not cleaned.get('cardholder_name'):
                self.add_error('cardholder_name', 'Cardholder name is required for card payments.')
            card_number = cleaned.get('card_number', '').replace(' ', '').replace('-', '')
            if not card_number or not card_number.isdigit() or not (13 <= len(card_number) <= 16):
                self.add_error('card_number', 'Valid card number is required (13-16 digits).')
            expiry = cleaned.get('expiry', '')
            import re
            if not re.match(r'^\d{2}/\d{2}$', expiry):
                self.add_error('expiry', 'Expiry must be MM/YY.')
            else:
                month = int(expiry[:2])
                if month < 1 or month > 12:
                    self.add_error('expiry', 'Expiry month must be between 01 and 12.')
            cvv = cleaned.get('cvv', '')
            if not cvv.isdigit() or not (3 <= len(cvv) <= 4):
                self.add_error('cvv', 'CVV must be 3 or 4 digits.')

        elif method == 'paypal':
            if not cleaned.get('paypal_email'):
                self.add_error('paypal_email', 'PayPal email is required.')

        elif method == 'bank_transfer':
            if not cleaned.get('bank_account'):
                self.add_error('bank_account', 'Bank account number is required.')
            if not cleaned.get('bank_routing'):
                self.add_error('bank_routing', 'Routing number is required.')

        return cleaned


class AdminModifyReservationForm(forms.Form):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
    ]
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    admin_notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Admin notes'})
    )
