from django import forms
from django.utils import timezone


class RoomSearchForm(forms.Form):
    SORT_CHOICES = [
        ('', 'Sort by'),
        ('-average_rating', 'Highest Rated'),
        ('price_per_night', 'Price: Low to High'),
        ('-price_per_night', 'Price: High to Low'),
        ('name', 'Name A-Z'),
    ]
    ROOM_TYPES = [
        ('', 'All Types'),
        ('standard', 'Standard Room'),
        ('deluxe', 'Deluxe Room'),
        ('suite', 'Suite'),
        ('penthouse', 'Penthouse'),
        ('villa', 'Villa'),
        ('conference', 'Conference Room'),
        ('event_hall', 'Event Hall'),
    ]

    location = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Destination or city'})
    )
    check_in = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    check_out = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    guests = forms.IntegerField(
        required=False,
        min_value=1,
        max_value=50,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Guests', 'value': 1})
    )
    room_type = forms.ChoiceField(
        choices=ROOM_TYPES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    price_min = forms.DecimalField(
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Min price'})
    )
    price_max = forms.DecimalField(
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Max price'})
    )
    sort = forms.ChoiceField(
        choices=SORT_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    def clean(self):
        cleaned = super().clean()
        check_in = cleaned.get('check_in')
        check_out = cleaned.get('check_out')
        today = timezone.now().date()
        if check_in and check_in < today:
            self.add_error('check_in', 'Check-in date cannot be in the past.')
        if check_in and check_out and check_out <= check_in:
            self.add_error('check_out', 'Check-out must be after check-in.')
        return cleaned
