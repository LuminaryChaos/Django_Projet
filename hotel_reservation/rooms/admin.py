from django.contrib import admin
from .models import Room, RoomPhoto, Amenity, RoomAddOn


class RoomPhotoInline(admin.TabularInline):
    model = RoomPhoto
    extra = 3
    fields = ('image', 'caption', 'is_primary', 'order')


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('name', 'room_type', 'location', 'price_per_night', 'capacity', 'average_rating', 'is_active')
    list_filter = ('room_type', 'is_active', 'city')
    search_fields = ('name', 'location', 'city')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [RoomPhotoInline]
    filter_horizontal = ('amenities', 'add_ons')
    readonly_fields = ('average_rating', 'total_reviews', 'created_at', 'updated_at')
    fieldsets = (
        ('Basic Info', {'fields': ('name', 'slug', 'room_type', 'description')}),
        ('Details', {'fields': ('capacity', 'price_per_night', 'location', 'city', 'floor', 'area_sqm')}),
        ('Relations', {'fields': ('amenities', 'add_ons')}),
        ('Status', {'fields': ('is_active', 'average_rating', 'total_reviews', 'created_at', 'updated_at')}),
    )


@admin.register(Amenity)
class AmenityAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon')
    search_fields = ('name',)


@admin.register(RoomAddOn)
class RoomAddOnAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)
