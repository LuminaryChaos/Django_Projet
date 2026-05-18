import json
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.db.models import Q
from .models import Room, RoomPhoto
from .forms import RoomSearchForm
from reservations.models import Reservation


def room_list_view(request):
    form = RoomSearchForm(request.GET or None)
    rooms = Room.objects.filter(is_active=True).prefetch_related('photos', 'amenities')
    check_in = None
    check_out = None

    if form.is_valid():
        data = form.cleaned_data
        location = data.get('location')
        check_in = data.get('check_in')
        check_out = data.get('check_out')
        guests = data.get('guests')
        room_type = data.get('room_type')
        price_min = data.get('price_min')
        price_max = data.get('price_max')
        sort = data.get('sort')

        if location:
            rooms = rooms.filter(Q(location__icontains=location) | Q(city__icontains=location))
        if guests:
            rooms = rooms.filter(capacity__gte=guests)
        if room_type:
            rooms = rooms.filter(room_type=room_type)
        if price_min is not None:
            rooms = rooms.filter(price_per_night__gte=price_min)
        if price_max is not None:
            rooms = rooms.filter(price_per_night__lte=price_max)
        if check_in and check_out:
            booked_ids = Reservation.objects.filter(
                status__in=['pending', 'confirmed'],
                check_in__lt=check_out,
                check_out__gt=check_in,
            ).values_list('room_id', flat=True)
            rooms = rooms.exclude(id__in=booked_ids)
        if sort:
            rooms = rooms.order_by(sort)

    context = {
        'form': form,
        'rooms': rooms,
        'check_in': check_in,
        'check_out': check_out,
        'total_count': rooms.count(),
    }
    return render(request, 'rooms/list.html', context)


def room_detail_view(request, slug):
    room = get_object_or_404(Room, slug=slug, is_active=True)
    photos = room.photos.all()
    amenities = room.amenities.all()
    add_ons = room.add_ons.filter(is_active=True)
    reviews = room.reviews.filter(is_approved=True).select_related('user')[:10]

    context = {
        'room': room,
        'photos': photos,
        'amenities': amenities,
        'add_ons': add_ons,
        'reviews': reviews,
        'check_in': request.GET.get('check_in', ''),
        'check_out': request.GET.get('check_out', ''),
        'guests': request.GET.get('guests', '1'),
    }
    return render(request, 'rooms/detail.html', context)


def availability_api(request, room_id):
    """JSON endpoint for FullCalendar – returns booked date ranges as events."""
    room = get_object_or_404(Room, id=room_id)
    bookings = Reservation.objects.filter(
        room=room,
        status__in=['pending', 'confirmed'],
    ).values('check_in', 'check_out', 'status')

    events = []
    for b in bookings:
        color = '#dc3545' if b['status'] == 'confirmed' else '#ffc107'
        events.append({
            'title': 'Booked' if b['status'] == 'confirmed' else 'Pending',
            'start': b['check_in'].isoformat(),
            'end': b['check_out'].isoformat(),
            'color': color,
            'display': 'background',
        })
    return JsonResponse(events, safe=False)
