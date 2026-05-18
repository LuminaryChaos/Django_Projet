from django.urls import path
from . import views

app_name = 'reservations'

urlpatterns = [
    # Booking wizard
    path('book/<slug:slug>/step1/', views.booking_step1_view, name='booking_step1'),
    path('book/step2/', views.booking_step2_view, name='booking_step2'),
    path('book/step3/', views.booking_step3_view, name='booking_step3'),
    path('book/confirm/', views.booking_confirm_view, name='booking_confirm'),
    # Reservation pages
    path('confirmation/<str:reference>/', views.reservation_confirmation_view, name='confirmation'),
    path('<str:reference>/', views.reservation_detail_view, name='detail'),
    path('<str:reference>/cancel/', views.cancel_reservation_view, name='cancel'),
    # Admin dashboard
    path('manage/dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('manage/<str:reference>/approve/', views.admin_approve_view, name='admin_approve'),
    path('manage/<str:reference>/reject/', views.admin_reject_view, name='admin_reject'),
    path('manage/<str:reference>/modify/', views.admin_modify_view, name='admin_modify'),
]
