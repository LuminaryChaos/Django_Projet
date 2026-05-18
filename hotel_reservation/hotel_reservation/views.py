from django.shortcuts import render
from rooms.models import Room


def home_view(request):
    featured_rooms = Room.objects.filter(is_active=True).order_by('-average_rating')[:6]
    context = {
        'featured_rooms': featured_rooms,
    }
    return render(request, 'home.html', context)
