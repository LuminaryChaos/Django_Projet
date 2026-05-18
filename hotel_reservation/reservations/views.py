import json
from decimal import Decimal
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from rooms.models import Room, RoomAddOn
from .models import Reservation, AddOnSelection, Payment
from .forms import (
    BookingStep1Form, BookingStep2Form,
    BookingStep3PaymentForm, AdminModifyReservationForm
)
from .tasks import send_booking_confirmation_email, send_cancellation_email


def is_staff(user):
    return user.is_staff


# ─── STEP 1: Select Dates / Add-ons ──────────────────────────────────────────

@login_required
def booking_step1_view(request, slug):
    room = get_object_or_404(Room, slug=slug, is_active=True)
    initial = {
        'check_in': request.GET.get('check_in', ''),
        'check_out': request.GET.get('check_out', ''),
        'guests': request.GET.get('guests', 1),
    }
    if request.method == 'POST':
        form = BookingStep1Form(room=room, data=request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            check_in = cd['check_in']
            check_out = cd['check_out']
            nights = (check_out - check_in).days
            add_ons_data = []
            quantities_raw = cd.get('add_on_quantities', '{}')
            try:
                quantities = json.loads(quantities_raw) if quantities_raw else {}
            except (json.JSONDecodeError, ValueError):
                quantities = {}

            for ao in cd.get('add_ons', []):
                qty = int(quantities.get(str(ao.id), 1))
                add_ons_data.append({
                    'id': ao.id,
                    'name': ao.name,
                    'price': str(ao.price),
                    'quantity': qty,
                    'subtotal': str(ao.price * qty),
                })

            addon_total = sum(Decimal(a['subtotal']) for a in add_ons_data)
            room_total = room.price_per_night * nights
            total = room_total + addon_total

            request.session['booking'] = {
                'room_id': room.id,
                'room_name': room.name,
                'room_slug': room.slug,
                'check_in': check_in.isoformat(),
                'check_out': check_out.isoformat(),
                'nights': nights,
                'guests': cd['guests'],
                'add_ons': add_ons_data,
                'room_total': str(room_total),
                'addon_total': str(addon_total),
                'total': str(total),
                'special_requests': '',
            }
            return redirect('reservations:booking_step2')
    else:
        form = BookingStep1Form(room=room, initial=initial)

    context = {
        'room': room,
        'form': form,
        'step': 1,
    }
    return render(request, 'reservations/step1.html', context)


# ─── STEP 2: Confirm Booking ──────────────────────────────────────────────────

@login_required
def booking_step2_view(request):
    booking = request.session.get('booking')
    if not booking:
        messages.error(request, 'Your booking session expired. Please start again.')
        return redirect('rooms:list')

    room = get_object_or_404(Room, id=booking['room_id'])

    if request.method == 'POST':
        form = BookingStep2Form(request.POST)
        if form.is_valid():
            booking['special_requests'] = form.cleaned_data.get('special_requests', '')
            request.session['booking'] = booking
            return redirect('reservations:booking_step3')
    else:
        form = BookingStep2Form()

    context = {
        'booking': booking,
        'room': room,
        'form': form,
        'step': 2,
    }
    return render(request, 'reservations/step2.html', context)


# ─── STEP 3: Payment ─────────────────────────────────────────────────────────

@login_required
def booking_step3_view(request):
    booking = request.session.get('booking')
    if not booking:
        messages.error(request, 'Your booking session expired. Please start again.')
        return redirect('rooms:list')

    room = get_object_or_404(Room, id=booking['room_id'])

    if request.method == 'POST':
        form = BookingStep3PaymentForm(request.POST)
        if form.is_valid():
            payment_method = form.cleaned_data['payment_method']
            booking['payment_method'] = payment_method

            if payment_method in ('credit_card', 'debit_card'):
                booking['cardholder_name'] = form.cleaned_data.get('cardholder_name', '')
                card_number = form.cleaned_data.get('card_number', '').replace(' ', '').replace('-', '')
                booking['card_last_four'] = card_number[-4:] if len(card_number) >= 4 else ''
            elif payment_method == 'paypal':
                booking['paypal_email'] = form.cleaned_data.get('paypal_email', '')
                booking['cardholder_name'] = 'PayPal User'
                booking['card_last_four'] = ''
            else:
                booking['bank_account'] = form.cleaned_data.get('bank_account', '')
                booking['bank_routing'] = form.cleaned_data.get('bank_routing', '')
                booking['cardholder_name'] = 'Bank Transfer'
                booking['card_last_four'] = ''

            request.session['booking'] = booking
            return redirect('reservations:booking_confirm')
    else:
        form = BookingStep3PaymentForm()

    context = {
        'booking': booking,
        'room': room,
        'form': form,
        'step': 3,
    }
    return render(request, 'reservations/step3_payment.html', context)


# ─── STEP 4: Confirm & Create Reservation ────────────────────────────────────

@login_required
def booking_confirm_view(request):
    booking = request.session.get('booking')
    if not booking:
        messages.error(request, 'Your booking session expired. Please start again.')
        return redirect('rooms:list')

    room = get_object_or_404(Room, id=booking['room_id'])

    from datetime import date
    check_in = date.fromisoformat(booking['check_in'])
    check_out = date.fromisoformat(booking['check_out'])

    # If already processed in this session, redirect to confirmation
    existing_reference = request.session.get('booking_processed_reference')
    if existing_reference:
        return redirect('reservations:confirmation', reference=existing_reference)

    # If we already have a matching reservation for this user/room/dates, reuse it
    existing_same = Reservation.objects.filter(
        user=request.user,
        room=room,
        check_in=check_in,
        check_out=check_out,
        status__in=['pending', 'confirmed', 'completed'],
    ).order_by('-created_at').first()

    if existing_same:
        request.session.pop('booking', None)
        request.session['booking_processed_reference'] = existing_same.reference
        messages.info(request, 'Your booking is already confirmed. Redirecting to your reservation.')
        return redirect('reservations:confirmation', reference=existing_same.reference)

    # Check availability one final time
    conflict = Reservation.objects.filter(
        room=room,
        status__in=['pending', 'confirmed'],
        check_in__lt=check_out,
        check_out__gt=check_in,
    ).exists()

    if conflict:
        messages.error(request, 'Sorry, this room was just booked. Please choose different dates.')
        request.session.pop('booking', None)
        return redirect('rooms:detail', slug=room.slug)

    # Create reservation atomically to avoid race conditions
    with transaction.atomic():
        reservation = Reservation.objects.create(
        user=request.user,
        room=room,
        check_in=check_in,
        check_out=check_out,
        guests=booking['guests'],
        total_price=Decimal(booking['total']),
        special_requests=booking.get('special_requests', ''),
        status='pending',
    )

    # Create add-on selections
    for ao_data in booking.get('add_ons', []):
        try:
            add_on = RoomAddOn.objects.get(id=ao_data['id'])
            AddOnSelection.objects.create(
                reservation=reservation,
                add_on=add_on,
                quantity=ao_data['quantity'],
            )
        except RoomAddOn.DoesNotExist:
            pass

    # Simulate payment
    Payment.objects.create(
        reservation=reservation,
        amount=Decimal(booking['total']),
        method=booking.get('payment_method', 'credit_card'),
        status='completed',
        cardholder_name=booking.get('cardholder_name', ''),
        card_last_four=booking.get('card_last_four', ''),
    )

    # Update reservation to confirmed after payment
    reservation.status = 'confirmed'
    reservation.save()

    # Send confirmation email (Celery task)
    send_booking_confirmation_email.delay(reservation.id)

    # Clear session and mark booking processed
    request.session.pop('booking', None)
    request.session['booking_processed_reference'] = reservation.reference

    messages.success(request, f'Booking confirmed! Your reference is {reservation.reference}.')
    return redirect('reservations:confirmation', reference=reservation.reference)


# ─── Confirmation Page ────────────────────────────────────────────────────────

@login_required
def reservation_confirmation_view(request, reference):
    reservation = get_object_or_404(
        Reservation, reference=reference, user=request.user
    )
    return render(request, 'reservations/confirmation.html', {'reservation': reservation})


# ─── Reservation Detail ───────────────────────────────────────────────────────

@login_required
def reservation_detail_view(request, reference):
    reservation = get_object_or_404(
        Reservation, reference=reference, user=request.user
    )
    return render(request, 'reservations/detail.html', {
        'reservation': reservation,
        'today': timezone.now().date()
    })


# ─── Cancel Reservation ───────────────────────────────────────────────────────

@login_required
def cancel_reservation_view(request, reference):
    reservation = get_object_or_404(
        Reservation, reference=reference, user=request.user
    )
    if reservation.status not in ('pending', 'confirmed'):
        messages.error(request, 'This reservation cannot be cancelled.')
        return redirect('reservations:detail', reference=reference)

    if request.method == 'POST':
        reservation.status = 'cancelled'
        reservation.save()
        send_cancellation_email.delay(reservation.id)
        messages.success(request, f'Reservation {reference} has been cancelled.')
        return redirect('accounts:history')

    return render(request, 'reservations/cancel_confirm.html', {'reservation': reservation})


# ─── Admin Dashboard ─────────────────────────────────────────────────────────

@login_required
@user_passes_test(is_staff)
def admin_dashboard_view(request):
    status_filter = request.GET.get('status', '')
    reservations = Reservation.objects.select_related('user', 'room').order_by('-created_at')
    if status_filter:
        reservations = reservations.filter(status=status_filter)

    counts = {
        'all': Reservation.objects.count(),
        'pending': Reservation.objects.filter(status='pending').count(),
        'confirmed': Reservation.objects.filter(status='confirmed').count(),
        'cancelled': Reservation.objects.filter(status='cancelled').count(),
        'completed': Reservation.objects.filter(status='completed').count(),
        'rejected': Reservation.objects.filter(status='rejected').count(),
    }

    context = {
        'reservations': reservations,
        'counts': counts,
        'status_filter': status_filter,
    }
    return render(request, 'reservations/admin_dashboard.html', context)


@login_required
@user_passes_test(is_staff)
def admin_approve_view(request, reference):
    reservation = get_object_or_404(Reservation, reference=reference)
    reservation.status = 'confirmed'
    reservation.save()
    send_booking_confirmation_email.delay(reservation.id)
    messages.success(request, f'Reservation {reference} approved.')
    return redirect('reservations:admin_dashboard')


@login_required
@user_passes_test(is_staff)
def admin_reject_view(request, reference):
    reservation = get_object_or_404(Reservation, reference=reference)
    reservation.status = 'rejected'
    reservation.save()
    send_cancellation_email.delay(reservation.id)
    messages.warning(request, f'Reservation {reference} rejected.')
    return redirect('reservations:admin_dashboard')


@login_required
@user_passes_test(is_staff)
def admin_modify_view(request, reference):
    reservation = get_object_or_404(Reservation, reference=reference)
    if request.method == 'POST':
        form = AdminModifyReservationForm(request.POST)
        if form.is_valid():
            reservation.status = form.cleaned_data['status']
            reservation.admin_notes = form.cleaned_data['admin_notes']
            reservation.save()
            messages.success(request, f'Reservation {reference} updated.')
            return redirect('reservations:admin_dashboard')
    else:
        form = AdminModifyReservationForm(initial={
            'status': reservation.status,
            'admin_notes': reservation.admin_notes,
        })
    return render(request, 'reservations/admin_modify.html', {
        'reservation': reservation,
        'form': form,
    })
