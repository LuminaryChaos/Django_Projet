"""
WSGI config for hotel_reservation project.
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_reservation.settings')
application = get_wsgi_application()
