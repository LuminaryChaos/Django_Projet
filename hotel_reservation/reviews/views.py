from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from rooms.models import Room
from reservations.models import Reservation
from .models import Review
from .forms import ReviewForm


@login_required
def submit_review_view(request, reference):
    reservation = get_object_or_404(Reservation, reference=reference, user=request.user)

    if hasattr(reservation, 'review'):
        messages.info(request, 'You have already reviewed this stay.')
        return redirect('reservations:detail', reference=reference)

    if not reservation.can_review:
        messages.error(request, 'You can only review completed stays.')
        return redirect('reservations:detail', reference=reference)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.reservation = reservation
            review.user = request.user
            review.room = reservation.room
            review.save()
            messages.success(request, 'Thank you for your review!')
            return redirect('reservations:detail', reference=reference)
    else:
        form = ReviewForm()

    return render(request, 'reviews/form.html', {
        'form': form,
        'reservation': reservation,
        'room': reservation.room,
    })


def room_reviews_view(request, slug):
    room = get_object_or_404(Room, slug=slug)
    reviews = Review.objects.filter(room=room, is_approved=True).select_related('user')
    return render(request, 'reviews/list.html', {'room': room, 'reviews': reviews})
