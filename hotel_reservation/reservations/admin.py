from django.contrib import admin
from .models import Reservation, AddOnSelection, Payment


class AddOnSelectionInline(admin.TabularInline):
    model = AddOnSelection
    extra = 0
    readonly_fields = ('add_on', 'quantity')


class PaymentInline(admin.StackedInline):
    model = Payment
    can_delete = False
    readonly_fields = ('transaction_id', 'amount', 'method', 'status', 'cardholder_name', 'card_last_four', 'timestamp')


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('reference', 'user', 'room', 'check_in', 'check_out', 'status', 'total_price', 'created_at')
    list_filter = ('status', 'created_at', 'check_in')
    search_fields = ('reference', 'user__username', 'user__email', 'room__name')
    readonly_fields = ('reference', 'created_at', 'updated_at')
    inlines = [AddOnSelectionInline, PaymentInline]
    actions = ['approve_reservations', 'reject_reservations', 'mark_completed']
    fieldsets = (
        ('Reservation Info', {'fields': ('reference', 'user', 'room', 'status')}),
        ('Dates & Guests', {'fields': ('check_in', 'check_out', 'guests', 'total_price')}),
        ('Notes', {'fields': ('special_requests', 'admin_notes')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at', 'reminder_sent')}),
    )

    def approve_reservations(self, request, queryset):
        updated = queryset.filter(status='pending').update(status='confirmed')
        self.message_user(request, f'{updated} reservation(s) approved.')
    approve_reservations.short_description = 'Approve selected reservations'

    def reject_reservations(self, request, queryset):
        updated = queryset.filter(status='pending').update(status='rejected')
        self.message_user(request, f'{updated} reservation(s) rejected.')
    reject_reservations.short_description = 'Reject selected reservations'

    def mark_completed(self, request, queryset):
        updated = queryset.filter(status='confirmed').update(status='completed')
        self.message_user(request, f'{updated} reservation(s) marked as completed.')
    mark_completed.short_description = 'Mark selected as completed'


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'reservation', 'amount', 'method', 'status', 'timestamp')
    list_filter = ('status', 'method')
    readonly_fields = ('transaction_id', 'timestamp')
