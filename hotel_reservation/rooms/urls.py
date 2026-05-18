from django.urls import path
from . import views

app_name = 'rooms'

urlpatterns = [
    path('', views.room_list_view, name='list'),
    path('<slug:slug>/', views.room_detail_view, name='detail'),
    path('<int:room_id>/availability/', views.availability_api, name='availability_api'),
]
