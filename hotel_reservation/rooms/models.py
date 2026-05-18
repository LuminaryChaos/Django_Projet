from django.db import models
from django.utils.text import slugify


class Amenity(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=50, default='fas fa-check', help_text='FontAwesome icon class')

    class Meta:
        verbose_name_plural = 'Amenities'

    def __str__(self):
        return self.name


class RoomAddOn(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    icon = models.CharField(max_length=50, default='fas fa-plus-circle')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.name} (${self.price})'


class Room(models.Model):
    ROOM_TYPE_CHOICES = [
        ('standard', 'Standard Room'),
        ('deluxe', 'Deluxe Room'),
        ('suite', 'Suite'),
        ('penthouse', 'Penthouse'),
        ('villa', 'Villa'),
        ('conference', 'Conference Room'),
        ('event_hall', 'Event Hall'),
    ]

    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    room_type = models.CharField(max_length=20, choices=ROOM_TYPE_CHOICES, default='standard')
    description = models.TextField()
    capacity = models.PositiveIntegerField(default=2)
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    location = models.CharField(max_length=200)
    city = models.CharField(max_length=100, default='')
    floor = models.IntegerField(default=1)
    area_sqm = models.DecimalField(max_digits=7, decimal_places=2, default=20)
    amenities = models.ManyToManyField(Amenity, blank=True)
    add_ons = models.ManyToManyField(RoomAddOn, blank=True)
    is_active = models.BooleanField(default=True)
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    total_reviews = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-average_rating', 'name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while Room.objects.filter(slug=slug).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_primary_photo(self):
        primary = self.photos.filter(is_primary=True).first()
        if primary:
            return primary
        return self.photos.first()

    def update_rating(self):
        from reviews.models import Review
        reviews = Review.objects.filter(room=self, is_approved=True)
        count = reviews.count()
        if count > 0:
            total = sum(r.rating for r in reviews)
            self.average_rating = round(total / count, 2)
        else:
            self.average_rating = 0.00
        self.total_reviews = count
        self.save(update_fields=['average_rating', 'total_reviews'])


class RoomPhoto(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='rooms/')
    caption = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', '-is_primary']

    def __str__(self):
        return f'{self.room.name} - Photo {self.id}'
