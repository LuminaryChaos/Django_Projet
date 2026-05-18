from django.urls import path
from . import views

app_name = 'reviews'

urlpatterns = [
    path('room/<slug:slug>/', views.room_reviews_view, name='room_reviews'),
    path('submit/<str:reference>/', views.submit_review_view, name='submit'),
]
